"""Durable cooperative task-tree scheduler; model proposals choose delegation.

One controller performs one ready task turn at a time. It yields at human or
independent-review boundaries and never replays an uncertain provider/tool turn.
This is infrastructure, not evidence of live-model collaboration quality.

Opt-in (`parallel_model_calls=2`): one controller step may overlap the provider
requests of up to two independent ready tasks. Selection, atomic budget
reservation, request snapshots, response recording and every tool effect stay
on the controller thread in short SQLite transactions; worker threads only wait
on provider I/O and never touch the database, files or tools.
"""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
import json
import time
from uuid import uuid4

from . import budget, recovery
from .deepseek import DeepSeekClient, DeepSeekHTTP
from .hkgai import HKGAIClient, HKGAIHTTP
from .gateway import ToolGateway, _SPECS
from .runner import Limits, PreparedTurn, RunnerError, TaskRunner
from .core import WorkflowError
from .delegation import NAMED_INPUT_POLICY, input_records, normalize_inputs
from .model_context import CONTEXT_POLICY, peer_description

ROLE_DEADLINE = "Assigned task duration exhausted; partial artifacts retained"


@dataclass(frozen=True)
class Role:
    instructions: str
    tools: tuple
    delegates: tuple = ()
    limits: Limits = Limits()
    tool_calls: int = 32

    def __post_init__(self):
        if (not isinstance(self.instructions, str) or not self.instructions.strip()
                or len(self.instructions) > 4096 or not isinstance(self.limits, Limits)
                or not isinstance(self.tools, tuple) or not self.tools
                or any(not isinstance(name, str) for name in self.tools)
                or len(set(self.tools)) != len(self.tools)
                or not isinstance(self.delegates, tuple)
                or any(not isinstance(name, str) or not name.strip() for name in self.delegates)
                or len(set(self.delegates)) != len(self.delegates)
                or type(self.tool_calls) is not int or not 1 <= self.tool_calls <= 1000):
            raise RunnerError("Provide bounded role instructions, distinct tools/delegates, and explicit limits")


class MultiAgentScheduler:
    def __init__(self, workflow, files, root, *, human, roles, clients, mode,
                 constraints, verifier_factory, acceptance_id, limits=budget.TreeLimits(),
                 memory=None, executor=None, git=None, retrieval=None, capture_memory=False, child_retries=0, message_floor=0,
                 delegation_rules=None, delegation_inputs=None, allow_html=False, show_execution_budget=False,
                 finish_policy=None, parallel_model_calls=1, stable_prompt_prefix=False, pause_on_limits=False,
                 delivery_guidance=False, named_input_check=False):
        self.workflow, self.files, self.root = workflow, files, root
        if type(named_input_check) is not bool:
            raise RunnerError("Named delegation input check requires an explicit boolean setting")
        if type(delivery_guidance) is not bool:
            raise RunnerError("Delivery guidance requires an explicit boolean setting")
        self.delivery_guidance = delivery_guidance
        if type(pause_on_limits) is not bool or (pause_on_limits and finish_policy is not None):
            raise RunnerError("Budget pausing is explicit and cannot use the experimental forced finish protocol")
        self.pause_on_limits = pause_on_limits
        if type(stable_prompt_prefix) is not bool:
            raise RunnerError("Stable prompt prefix requires an explicit boolean setting")
        self.stable_prompt_prefix = stable_prompt_prefix  # Opt-in; like parallel calls, not persisted.
        if type(parallel_model_calls) is not int or parallel_model_calls not in (1, 2):
            raise RunnerError("Parallel model calls are 1 (sequential, the default) or 2")
        self.parallel_model_calls = parallel_model_calls
        self.human, self.roles, self.clients = human, dict(roles), dict(clients)
        self.mode, self.constraints = mode, constraints
        if type(allow_html) is not bool:
            raise RunnerError("HTML output requires an explicit trusted format setting")
        self.allow_html = allow_html
        if type(show_execution_budget) is not bool:
            raise RunnerError("Execution-budget guidance requires an explicit boolean setting")
        self.show_execution_budget = show_execution_budget
        # Proposed 2026-11-19: hierarchical completion budget and Finish Mode (agent_lab.completion).
        if finish_policy is not None and (not isinstance(finish_policy, budget.FinishPolicy) or not show_execution_budget):
            raise RunnerError("A finish policy is an explicit FinishPolicy with the execution budget shown")
        self.finish_policy = finish_policy
        self.verifier_factory, self.acceptance_id = verifier_factory, acceptance_id
        self.delegation_rules = delegation_rules
        self.delegation_inputs = normalize_inputs(delegation_inputs)
        if any(a not in self.roles for a, _, _ in self.delegation_inputs):
            raise RunnerError("Delegation input requirements must name configured roles")
        self.memory, self.executor, self.git = memory, executor, git
        self.retrieval, self.capture_memory = retrieval, capture_memory
        if type(capture_memory) is not bool or (capture_memory and memory is None):
            raise RunnerError("Outcome capture requires an explicit memory backend")
        self.child_retries = child_retries
        if type(message_floor) is not int or message_floor < 0:
            raise RunnerError("Message boundary must be a nonnegative sequence number")
        self.message_floor = message_floor
        self.owner = uuid4().hex
        task = workflow.task(root, human)
        if (task["parent"] or not self.roles or len(self.roles) > 16
                or self.roles.keys() != self.clients.keys() or task["assignee"] not in self.roles
                or not callable(verifier_factory) or not isinstance(acceptance_id, str)
                or not acceptance_id.strip() or len(acceptance_id) > 128
                or mode not in {"offline_fixture", "live"}
                or not isinstance(constraints, list) or len(constraints) > 100
                or any(not isinstance(item, str) or not item.strip() or len(item) > 4096 for item in constraints)):
            raise RunnerError("Configure a root goal, eligible roles, constraints, and a versioned trusted acceptance policy")
        if files.workflow is not workflow or workflow._row("actors", human)["kind"] != "human":
            raise RunnerError("Configure matching file tools and a human conversation member")
        if ((memory is not None and memory.workflow is not workflow)
                or (executor is not None and (executor.workflow is not workflow or executor.files is not files))
                or (git is not None and git.workflow is not workflow)
                or (retrieval is not None and (retrieval.workflow is not workflow or retrieval.files is not files))):
            raise RunnerError("Scheduler backends must belong to the same workflow and files")
        self.constraints = list(constraints)
        models = set()
        for agent, role in self.roles.items():
            workflow._member(task["chat"], agent)
            if (workflow._row("actors", agent)["kind"] != "agent" or not isinstance(role, Role)
                    or not set(role.delegates) <= self.roles.keys()
                    or bool(role.delegates) != bool(set(role.tools) & {"delegate_task", "delegate_with_inputs"})
                    or not set(role.tools) <= _SPECS.keys()
                    or (set(role.tools) & {"search_memory", "select_memory", "record_lesson"} and memory is None)
                    or (set(role.tools) & {"search_web", "retrieve_text"} and retrieval is None)
                    or ("run_python" in role.tools and executor is None)
                    or (any(name.startswith("git_") for name in role.tools) and git is None)
                    or not isinstance(self.clients[agent], DeepSeekClient)):
                raise RunnerError("Roles must match trusted capabilities, agents, delegates, and provider clients")
            if self.clients[agent].tool_choice == 'required' and 'submit_for_verification' not in role.tools:
                raise RunnerError("Required-action roles need the independent verification proposal tool")
            models.add(self.clients[agent].model)
            # Validate transport mode before persisting a schedulable run.
            if (mode == "live") != (type(self.clients[agent].transport) in (DeepSeekHTTP, HKGAIHTTP)):
                raise RunnerError("Live and synthetic scheduler transports cannot be interchanged")
            if mode == "live" and type(self.clients[agent]) is not (
                    HKGAIClient if type(self.clients[agent].transport) is HKGAIHTTP else DeepSeekClient):
                raise RunnerError("Live client protocol must match its selected provider")
        if len(models) != 1:
            raise RunnerError("Use the same explicit allowed-model identifier for every role")
        if mode == "live" and len({type(c.transport) for c in self.clients.values()}) != 1:
            raise RunnerError("Use the same explicit allowed provider for every role")
        # The acceptance callable itself remains trusted application code, never
        # a tool argument. Its stable ID must change if its behavior changes.
        settings = {"human": human, "roles": {key: asdict(value) for key, value in self.roles.items()},
            "clients": {key: {"model": client.model, "max_output_tokens": client.max_tokens,
                              **({'tool_choice': client.tool_choice} if client.tool_choice != 'auto' else {})}
                        for key, client in self.clients.items()},
            "mode": mode, "constraints": constraints, "acceptance_id": acceptance_id,
            "memory_namespace": memory.namespace if memory is not None else None,
            "executor": executor.configuration() if executor is not None else None}
        if mode == "live" and type(next(iter(self.clients.values())).transport) is HKGAIHTTP:
            settings["provider"] = {"name": "hkgai", "endpoint": HKGAIHTTP.endpoint}
            if next(iter(self.clients.values())).transport.stream:
                settings["provider"]["streaming"] = True
        if show_execution_budget:
            settings["show_execution_budget"] = True
        if pause_on_limits:
            settings['pause_on_limits'] = True
        if delivery_guidance:
            settings['delivery_guidance'] = 'accepted-children-delivery-v1'
        # Opt-in and persisted like the other versioned policies (2026-12-13): an absent key keeps every existing
        # binding byte-identical, and a root bound either way cannot be resumed with the other setting.
        self.named_input_check = named_input_check
        if named_input_check:
            settings['delegation_input_check'] = NAMED_INPUT_POLICY
        if finish_policy is not None:
            settings["finish_policy"] = {"version": "completion-protocol-v2", **asdict(finish_policy)}
        if git is not None:  # Absent key keeps configurations persisted before Git support unchanged.
            settings["git"] = git.configuration()
        if retrieval is not None:
            settings["retrieval"] = retrieval.configuration()
        if capture_memory:
            settings["capture_memory"] = "terminal-observation-and-candidate-v1"
        if child_retries:
            settings["child_retries"] = child_retries
        if message_floor:
            settings["message_floor"] = message_floor
        if delegation_rules is not None:
            if (not isinstance(delegation_rules, tuple) or not 1 <= len(delegation_rules) <= 100
                    or any(not isinstance(r, tuple) or len(r) != 2 or not isinstance(r[0], str) or r[0] not in self.roles
                           or not isinstance(r[1], str) or not r[1].strip() or len(r[1]) > 4096 for r in delegation_rules)
                    or len(set(delegation_rules)) != len(delegation_rules)):
                raise RunnerError("Use distinct trusted delegation rules for configured roles")
            settings["delegation_rules"] = sorted(delegation_rules)
            settings["model_context"] = CONTEXT_POLICY
        if self.delegation_inputs:
            settings["delegation_inputs"] = input_records(self.delegation_inputs)
        if allow_html:
            settings["document_formats"] = ["md", "txt", "html"]
        config = json.dumps(settings, sort_keys=True, allow_nan=False)
        budget.configure(workflow, root, limits)
        workflow.db.execute("""CREATE TABLE IF NOT EXISTS scheduler_runs (
            root TEXT PRIMARY KEY REFERENCES tasks(id), config TEXT NOT NULL, owner TEXT
        )""")
        previous = workflow.db.execute("SELECT * FROM scheduler_runs WHERE root=?", (root,)).fetchone()
        if previous and previous["config"] != config:
            raise RunnerError("Persisted scheduler roles, constraints, model, tools, or acceptance policy differ")
        # An incompatible resume must not attach a finish policy to the old
        # tree before it is rejected. Budget enforcement reads this binding.
        if finish_policy is not None:
            budget.configure_finish_policy(workflow, root, finish_policy)
        recovery.configure(workflow, root, child_retries)
        with workflow._transaction():
            previous = workflow.db.execute("SELECT * FROM scheduler_runs WHERE root=?", (root,)).fetchone()
            if previous and previous["config"] != config:
                raise RunnerError("Persisted scheduler roles, constraints, model, tools, or acceptance policy differ")
            workflow.db.execute("INSERT OR IGNORE INTO scheduler_runs VALUES(?,?,NULL)", (root, config))

    def runner(self, task_id):
        """Trusted access for review/reconciliation; not a model-selected factory."""
        tree = {row["id"]: row for row in budget.descendants(self.workflow, self.root)}
        if task_id not in tree:
            raise RunnerError("Task is outside this scheduler's goal")
        task = tree[task_id]
        actor = task["assignee"]
        if actor not in self.roles:
            raise RunnerError("Delegated task has no configured role")
        role = self.roles[actor]
        gateway = ToolGateway(self.workflow, self.files, task_id, actor, human=self.human,
            allowed=role.tools, delegates=role.delegates, memory=self.memory,
            executor=self.executor, max_calls=role.tool_calls, git=self.git, retrieval=self.retrieval, message_floor=self.message_floor,
            delegation_rules=self.delegation_rules, delegation_inputs=self.delegation_inputs or None,
            named_input_check=self.named_input_check)
        acceptance = self.verifier_factory(dict(task))
        if acceptance is None:
            verifier, version = None, None
        elif isinstance(acceptance, tuple) and len(acceptance) == 2:
            verifier, version = acceptance
        else:
            raise RunnerError("Acceptance factory returns (trusted callable, version) or explicit review")
        return TaskRunner(gateway, self.clients[actor], mode=self.mode, constraints=self.constraints,
            limits=role.limits, verifier=verifier, verifier_id=version, allow_html=self.allow_html,
            show_execution_budget=self.show_execution_budget, stable_prompt_prefix=self.stable_prompt_prefix,
            pause_on_limits=self.pause_on_limits, delivery_guidance=self.delivery_guidance, role={
                "agent": actor, "instructions": role.instructions,
                "eligible_agents": {key: (peer_description(self.roles[key]) if self.delegation_rules is not None
                                         else self.roles[key].instructions) for key in role.delegates},
            })

    def status(self):
        root = self.workflow.task(self.root, self.human)
        shared = budget.status(self.workflow, self.root)
        return {"mode": self.mode, "root_task": self.root, "task_state": root["state"],
            "budget": shared,
            "tasks": [{key: task[key] for key in ("id", "parent", "assignee", "state", "depth")}
                      for task in budget.descendants(self.workflow, self.root)],
            "model_calls": 0 if self.mode == "offline_fixture" else None,
            "live_model_attempts": shared["attempts"] if self.mode == "live" else 0,
            "benchmark_valid": False}

    def _fail(self, reason):
        root = self.workflow.task(self.root, self.human)
        if root["state"] == "pending":
            self.workflow.start_task(self.root, root["assignee"])
        if root["state"] not in {"succeeded", "failed", "cancelled"}:
            self.workflow.finish_task(self.root, root["assignee"], error=reason)
        return self.status() | {"state": "terminal", "reason": reason}

    def _open_budget_pause(self):
        last = self.workflow.db.execute(
            "SELECT kind, detail FROM events WHERE task=? AND kind IN "
            "('execution_budget_paused','execution_budget_resumed','execution_limits_extended') "
            "ORDER BY sequence DESC LIMIT 1", (self.root,)).fetchone()
        if last and last["kind"] == "execution_budget_paused":
            return json.loads(last["detail"])["reason"]

    def _budget_stop(self, reason):
        if not self.pause_on_limits:
            return self._fail(reason)
        with self.workflow._transaction():
            if self._open_budget_pause() != reason:
                self.workflow._event(self.root, self.human, 'execution_budget_paused', {
                    'reason': reason, 'outcome': 'undecided', 'automatic_resume': False})
        return self.status() | {'state': 'blocked', 'needs': [
            {'task': self.root, 'kind': 'execution_budget', 'reason': reason}]}

    def _advance(self):
        if self.workflow.task(self.root, self.human)["state"] in {"succeeded", "failed", "cancelled"}:
            return self.status() | {"state": "terminal"}
        try:
            budget.check(self.workflow, self.root, after_response=True)
        except budget.TreeBudgetError as error:
            return self._budget_stop(str(error))
        tasks = budget.descendants(self.workflow, self.root)
        sessions = {}
        if self.workflow.db.execute("SELECT 1 FROM sqlite_master WHERE name='runner_sessions'").fetchone():
            sessions = {row["task"]: row for row in self.workflow.db.execute("""
                WITH RECURSIVE tree(id) AS (
                    SELECT ? UNION ALL SELECT t.id FROM tasks t JOIN tree ON t.parent=tree.id
                ) SELECT s.task,s.status,s.stop_reason FROM runner_sessions s JOIN tree ON tree.id=s.task
            """, (self.root,))}
        uncertain = [{"task": key, "kind": "reconciliation", "runner_state": row["status"]}
                     for key, row in sessions.items() if row["status"] in {"calling", "processing", "stopping", "provider_uncertain"}]
        if uncertain:
            return self.status() | {"state": "blocked", "needs": uncertain}
        active = recovery.active_tasks(self.workflow, tasks)
        for task in active:
            if task["state"] == "failed" and self.child_retries:
                try:
                    recovery.availability(self.workflow, task["parent"], task["id"], require_running=False)
                except recovery.ReplacementLimitExceeded as error:
                    # A replacement cap limits new children, not the parent's
                    # ability to integrate/review partial work or report failure.
                    # Independent siblings keep their already-authorized turns.
                    with self.workflow._transaction():
                        if not self.workflow.db.execute(
                                "SELECT 1 FROM events WHERE task=? AND kind='child_replacement_unavailable' "
                                "AND json_extract(detail,'$.failed_task')=?", (task["parent"], task["id"])).fetchone():
                            parent = self.workflow._row("tasks", task["parent"])
                            self.workflow._event(task["parent"], parent["assignee"], "child_replacement_unavailable", {
                                "failed_task": task["id"], "reason": str(error),
                                "instruction": "No further replacement is permitted. Finish other open work, then "
                                    "integrate only explicitly offered artifacts or report a blocker. Failed-child "
                                    "acceptance still requires the trusted review's exact exceptions."})
                except WorkflowError as error:
                    return self._fail(str(error))
                continue
            if task["state"] in {"failed", "cancelled"}:
                return self._fail("Delegated task " + task["id"] + " ended " + task["state"] + "; inspect its evidence before a new plan")
            if task["state"] in {"succeeded", "failed", "cancelled"}:
                continue
            # Deadline checks still apply to human/review/child waiting tasks.
            if task["assignee"] not in self.roles:
                return self._fail("Delegated task has no trusted configured role")
            if (budget.task_elapsed(self.workflow, task["id"], self.workflow.clock())
                    >= self.roles[task["assignee"]].limits.duration_seconds):
                return self._budget_stop(ROLE_DEADLINE)
        # An explicit advance can now pass the time checks on a saved run
        # paused by an older build that charged a sibling's provider wait.
        # Close the old interval before work resumes so the clock keeps ticking.
        if self.pause_on_limits and self._open_budget_pause() == ROLE_DEADLINE:
            with self.workflow._transaction():
                self.workflow._event(self.root, self.human, 'execution_budget_resumed', {
                    'reason': 'Explicit advance passed the tree and role deadlines after provider wait accounting.',
                    'limits_changed': False})
        needs = []
        if self.parallel_model_calls > 1:
            return self._advance_parallel(active, sessions, needs)
        for task in active:
            if not self._runnable(task, active, sessions, needs):
                continue
            runner = self.runner(task["id"])
            result = runner.step()
            if result.get("needs"):
                needs.append(self._need(task, result))
                continue
            return self.status() | {"state": "running", "advanced_task": task["id"]}
        return self.status() | {"state": "blocked", "needs": needs}

    def _runnable(self, task, active, sessions, needs):
        """Whether `task` may take a turn now; records why not in `needs`. Shared by both modes."""
        if task["state"] in {"succeeded", "failed", "cancelled"}:
            return False
        if task["state"].startswith("waiting_"):
            requests = [dict(row) for row in self.workflow.db.execute(
                "SELECT id,kind,responder,prompt,action FROM requests WHERE task=? AND answered=0 ORDER BY rowid",
                (task["id"],))]
            needs.append({"task": task["id"], "kind": task["state"], "requests": requests})
            return False
        if task['id'] in sessions and sessions[task['id']]['status'] in {'budget_paused', 'progress_paused'}:
            state = sessions[task['id']]['status']
            needs.append({'task': task['id'], 'kind': 'execution_budget' if state == 'budget_paused' else 'progress_review',
                          'reason': sessions[task['id']]['stop_reason']})
            return False
        if any(child["parent"] == task["id"] and child["state"] not in {"succeeded", "failed"} for child in active):
            return False  # A parent waits for every open child.
        if task["id"] in sessions and sessions[task["id"]]["status"] == "awaiting_verification":
            needs.append({"task": task["id"], "kind": "independent_verification"})
            return False
        if task["state"] == "pending":
            self.workflow.start_task(task["id"], task["assignee"])
        return True

    def _need(self, task, result):
        request_ids = [row["id"] for row in self.workflow.db.execute(
            "SELECT id FROM requests WHERE task=? AND approved=1 AND consumed=0 AND resume_revision=?",
            (task["id"], self.workflow.task(task["id"], task["assignee"])["revision"]))]
        return {"task": task["id"], "kind": result["needs"], "request_ids": request_ids}

    def _advance_parallel(self, active, sessions, needs):
        """Prepare up to N independent ready tasks, overlap their provider calls, apply in order.

        Only tasks that are runnable now are taken (a parent never runs beside its open
        children; a task that waits for an artifact or review is not runnable). Each
        prepare is its own transaction and reserves exactly one attempt, so shared
        caps and finish-window holds are checked against every earlier reservation.
        """
        prepared, advanced = [], []
        for task in active:
            if len(prepared) + len(advanced) >= self.parallel_model_calls:
                break
            if not self._runnable(task, active, sessions, needs):
                continue
            runner = self.runner(task["id"])
            outcome = runner.prepare()
            if isinstance(outcome, PreparedTurn):
                prepared.append((runner, outcome))
            elif outcome.get("needs"):
                needs.append(self._need(task, outcome))
            else:
                advanced.append(task["id"])  # A state change without a provider call (e.g. a limit stop).
        if not prepared and not advanced:
            return self.status() | {"state": "blocked", "needs": needs}
        started = time.monotonic()
        if len(prepared) > 1:
            with ThreadPoolExecutor(max_workers=len(prepared), thread_name_prefix="model-call") as pool:
                results = list(pool.map(lambda pair: pair[0].call(pair[1]), prepared))
        else:
            results = [runner.call(turn) for runner, turn in prepared]
        waited = time.monotonic() - started
        for (runner, turn), result in zip(prepared, results):
            runner.apply(turn, result)
            advanced.append(turn.task)
        if len(prepared) > 1:
            with self.workflow._transaction():
                self.workflow._event(self.root, self.human, "model_calls_overlapped", {
                    "tasks": [turn.task for _, turn in prepared], "attempts": [turn.number for _, turn in prepared],
                    "provider_wait_seconds": round(waited, 3), "max_concurrent": len(prepared)})
        return self.status() | {"state": "running", "advanced_task": advanced[0], "advanced_tasks": advanced,
                                "concurrent_model_calls": len(prepared)}

    def step(self):
        """Advance one ready task turn; a durable claim excludes other controllers."""
        with self.workflow._transaction():
            row = self.workflow.db.execute("SELECT owner FROM scheduler_runs WHERE root=?", (self.root,)).fetchone()
            if row["owner"] is not None:
                return self.status() | {"state": "blocked", "needs": [{"kind": "controller_reconciliation_or_busy"}]}
            self.workflow.db.execute("UPDATE scheduler_runs SET owner=? WHERE root=?", (self.owner, self.root))
        try:
            return self._advance()
        finally:
            with self.workflow._transaction():
                self.workflow.db.execute("UPDATE scheduler_runs SET owner=NULL WHERE root=? AND owner=?", (self.root, self.owner))
            if self.capture_memory:
                for task in budget.descendants(self.workflow, self.root):
                    if task["state"] in {"succeeded", "failed", "cancelled"}:
                        self.memory.observe_terminal(task["id"], task["assignee"])

    def recover_controller(self):
        """Trusted operator only, after confirming the previous worker stopped.

        This clears only the controller claim. Interrupted runner/tool effects
        still require their own inspection; no provider/tool call is replayed.
        """
        with self.workflow._transaction():
            self.workflow.db.execute("UPDATE scheduler_runs SET owner=NULL WHERE root=?", (self.root,))
            actor = self.workflow._row("tasks", self.root)["assignee"]
            self.workflow._event(self.root, actor, "scheduler_claim_reconciled")

    def run(self):
        while True:
            result = self.step()
            if result["state"] != "running":
                return result
