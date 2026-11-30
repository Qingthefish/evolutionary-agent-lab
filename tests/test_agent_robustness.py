"""Recovery and diagnostics from a review of 49 retained live runs (proposed 2026-11-29).

- A window closed while a task awaited the model left it 'calling' with no recovery.
- Invented artifact IDs, missing paths and shortened digests each cost a request with no hint.
- A proposal named a file the task never wrote; only the human review noticed.
Scripted transports and a loopback-free workflow only; no model calls.
"""
import hashlib
import itertools
import json
from pathlib import Path
import tempfile
import unittest

from agent_lab import budget
from agent_lab.core import Workflow, WorkflowError
from agent_lab.deepseek import DeepSeekClient
from agent_lab.evaluation.official_live import RECONCILE, reconcile
from agent_lab.files import FileTools
from agent_lab.gateway import ToolGateway, ToolRequestError
from agent_lab.runner import TaskRunner, mentioned_missing_files
from agent_lab.scheduler import MultiAgentScheduler, Role


_CALL_IDS = itertools.count()


class WindowClosed(BaseException):
    """Stands in for the process ending while the provider request is in flight."""


def reply(*calls, ident=[0]):
    out = []
    for name, args in calls:
        ident[0] += 1
        out.append({"id": f"c{ident[0]}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}})
    return json.dumps({"id": "r", "model": "synthetic", "usage": {"prompt_tokens": 5, "completion_tokens": 2,
        "total_tokens": 7}, "choices": [{"finish_reason": "tool_calls",
        "message": {"role": "assistant", "content": None, "tool_calls": out}}]}).encode()


class Scripted:
    def __init__(self, *steps):
        self.steps, self.calls = list(steps), 0

    def __call__(self, payload):
        self.calls += 1
        step = self.steps.pop(0)
        if isinstance(step, BaseException):
            raise step
        return step


class Base(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.workflow = Workflow(Path(directory.name) / "state.sqlite3")
        self.addCleanup(self.workflow.close)
        self.files = FileTools(self.workflow, Path(directory.name) / "files")
        self.addCleanup(self.files.close)
        for actor, kind in (("user", "human"), ("lead", "agent"), ("dev", "agent")):
            self.workflow.register_actor(actor, kind)
        self.chat = self.workflow.create_chat("group", ["user", "lead", "dev"])

    def events(self, task, kind):
        return [json.loads(e["detail"]) for e in self.workflow.events(task, "user") if e["kind"] == kind]


class InterruptedCallTests(Base):
    def scheduler(self, root, transport):
        return MultiAgentScheduler(self.workflow, self.files, root, human="user",
            roles={"lead": Role("Fixture role", ("create_text",), ())},
            clients={"lead": DeepSeekClient("synthetic", transport)}, mode="offline_fixture",
            constraints=[], acceptance_id="fixture-interrupted", verifier_factory=lambda task: None,
            limits=budget.TreeLimits(model_attempts=6))

    def test_a_call_left_awaiting_the_model_can_be_resent_once_by_the_operator(self):
        root = self.workflow.create_task(self.chat, "user", "lead", "Write note.txt")
        transport = Scripted(WindowClosed(), reply(("create_text", {"path": "note.txt", "content": "after"})))
        scheduler = self.scheduler(root, transport)
        with self.assertRaises(WindowClosed):
            scheduler.step()
        # The stopped process still holds the goal's claim, as after a real window close.
        self.workflow.db.execute("UPDATE scheduler_runs SET owner='stopped-process' WHERE root=?", (root,))
        self.workflow.db.commit()
        restarted = self.scheduler(root, transport)
        self.assertEqual(restarted.runner(root).status()["runner_state"], "calling")
        with self.assertRaises(WorkflowError):  # Plain resend still refuses an unreconciled call.
            restarted.runner(root).resend_after_transport_failure("too early")
        self.assertIn("calling", RECONCILE["resend"])
        result = reconcile(restarted, root, "resend", "Window closed while awaiting the model; reopened", human="user")
        self.assertEqual((result["runner_state_before"], result["runner_state_after"]), ("calling", "ready"))
        (interrupted,) = self.events(root, "provider_call_interrupted")
        self.assertEqual((interrupted["tools_released"], interrupted["usage"]), (0, "unknown"))
        turn = self.workflow.db.execute("SELECT status,ended FROM runner_turns WHERE task=? AND number=1", (root,)).fetchone()
        self.assertEqual(turn["status"], "provider_error")
        self.assertIsNotNone(turn["ended"])
        restarted.step()
        self.assertEqual(transport.calls, 2)  # Exactly one new attempt; nothing was retried automatically.
        self.assertEqual(self.files.read_text(root, "lead", "note.txt")["content"], "after")

    def test_only_a_call_awaiting_the_model_is_reconciled_this_way(self):
        root = self.workflow.create_task(self.chat, "user", "lead", "Write")
        scheduler = self.scheduler(root, Scripted())
        self.workflow.start_task(root, "lead")
        with self.assertRaises(WorkflowError):
            scheduler.runner(root).reconcile_interrupted_call("nothing is calling")


class HintTests(Base):
    def gateway(self, task, actor, allowed):
        return ToolGateway(self.workflow, self.files, task, actor, human="user", allowed=allowed, max_calls=16)

    def call(self, gateway, name, **arguments):
        # A counter, not id(): CPython 3.14 reuses freed object ids, which made two calls share an ID.
        return json.loads(gateway.dispatch({"id": f"h-{name}-{next(_CALL_IDS)}", "type": "function",
                                            "function": {"name": name, "arguments": json.dumps(arguments)}})["content"])

    def test_unknown_offer_and_missing_path_list_what_exists(self):
        lead = self.workflow.create_task(self.chat, "user", "lead", "Integrate")
        self.workflow.start_task(lead, "lead")
        dev = self.workflow.create_task(self.chat, "lead", "dev", "Build", parent=lead)
        self.workflow.start_task(dev, "dev")
        receipt = self.files.create_text(dev, "dev", "app.py", "print(1)\n")
        offer = self.files.offer_artifact(dev, "dev", "app.py", lead, expected_sha256=receipt["sha256"])
        self.files.create_text(lead, "lead", "README.md", "# Readme\n")
        gateway = self.gateway(lead, "lead", ["accept_artifact", "read_text"])
        wrong = self.call(gateway, "accept_artifact", artifact_id="0" * 32)
        self.assertFalse(wrong["ok"])
        self.assertEqual(wrong["hint"]["open_offers_to_this_task"],
                         [{"artifact_id": offer["artifact_id"], "source_path": "app.py", "sha256": receipt["sha256"]}])
        missing = self.call(gateway, "read_text", path="docs/README.md")
        self.assertEqual(missing["hint"]["existing_task_files"], ["README.md"])
        self.assertTrue(self.call(gateway, "read_text", path="README.md")["ok"])  # Success carries no hint.
        self.assertNotIn("hint", self.call(gateway, "read_text", path="README.md"))

    def test_a_malformed_digest_names_the_expected_form(self):
        task = self.workflow.create_task(self.chat, "user", "lead", "Edit")
        self.workflow.start_task(task, "lead")
        gateway = self.gateway(task, "lead", ["update_text"])
        with self.assertRaisesRegex(ToolRequestError, "full 64-character lowercase hex digest"):
            gateway.validate_batch([{"id": "u1", "type": "function", "function": {"name": "update_text",
                "arguments": json.dumps({"path": "a.md", "content": "x", "expected_sha256": "abc123"})}}])


class MentionedFilesTests(Base):
    def test_summary_mentions_are_matched_by_path_or_name(self):
        summary = ("Delivered booking.py, tests/test_booking.py and README.md; evidence in DELIVERY-SUMMARY.md. "
                   "See https://example.org/guide.html for the format. Version 1.2.3 unchanged.")
        self.assertEqual(mentioned_missing_files(summary, ["src/booking.py", "tests/test_booking.py", "README.md"]),
                         ["DELIVERY-SUMMARY.md"])
        self.assertEqual(mentioned_missing_files("No files named.", []), [])

    def test_the_proposal_records_missing_mentions_for_the_reviewer(self):
        task = self.workflow.create_task(self.chat, "user", "lead", "Write a report")
        self.workflow.start_task(task, "lead")
        transport = Scripted(reply(("create_text", {"path": "report.md", "content": "# Report\n"})),
                             reply(("submit_for_verification",
                                    {"summary": "Wrote report.md; hashes are listed in DELIVERY-SUMMARY.md."})))
        gateway = ToolGateway(self.workflow, self.files, task, "lead", human="user",
                              allowed=["create_text", "submit_for_verification"], max_calls=8)
        TaskRunner(gateway, DeepSeekClient("synthetic", transport), mode="offline_fixture", constraints=[]).run()
        (proposal,) = self.events(task, "completion_proposed")
        self.assertEqual(proposal["mentioned_files_missing"], ["DELIVERY-SUMMARY.md"])


if __name__ == "__main__":
    unittest.main()
