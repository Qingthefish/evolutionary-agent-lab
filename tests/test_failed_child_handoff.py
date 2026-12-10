"""A failed subtask's unoffered files are disclosed to the human reviewer only (proposed 2026-12-09).

The parent model still cannot see or accept them; this only tells the reviewer they exist.
Scripted transports; no model calls.
"""
import json
from pathlib import Path
import tempfile
import unittest

from agent_lab import completion
from agent_lab.core import Workflow, WorkflowError
from agent_lab.deepseek import DeepSeekClient
from agent_lab.files import FileTools
from agent_lab.gateway import ToolGateway
from agent_lab.runner import TaskRunner


def reply(*calls, ident=[0]):
    out = []
    for name, args in calls:
        ident[0] += 1
        out.append({"id": f"f{ident[0]}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}})
    return json.dumps({"id": "r", "model": "synthetic", "usage": {"prompt_tokens": 5, "completion_tokens": 2,
        "total_tokens": 7}, "choices": [{"finish_reason": "tool_calls",
        "message": {"role": "assistant", "content": None, "tool_calls": out}}]}).encode()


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
        chat = self.workflow.create_chat("group", ["user", "lead", "dev"])
        self.lead = self.workflow.create_task(chat, "user", "lead", "Integrate")
        self.workflow.start_task(self.lead, "lead")
        self.dev = self.workflow.create_task(chat, "lead", "dev", "Build", parent=self.lead)
        self.workflow.start_task(self.dev, "dev")


class FailedChildFilesTests(Base):
    def make_proposal(self, *, retry=False):
        """Exercise actual runner proposals without the optional budget display."""
        self.files.create_text(self.dev, "dev", "private-draft.md", "# Private draft\n")
        self.workflow.finish_task(self.dev, "dev", error="Synthetic failed child")
        steps = [reply(("create_text", {"path": "report.md", "content": "# Report\n"})),
                 reply(("submit_for_verification", {"summary": "Independent report; child failed."}))]
        if retry:
            steps.append(reply(("submit_for_verification", {"summary": "Clarified limitations; report.md retained."})))
        transport = DeepSeekClient("synthetic", lambda payload: steps.pop(0))
        gateway = ToolGateway(self.workflow, self.files, self.lead, "lead", human="user",
                              allowed=["create_text", "submit_for_verification"], max_calls=8)
        runner = TaskRunner(gateway, transport, mode="offline_fixture", constraints=[], show_execution_budget=False)
        runner.run()
        return runner

    def test_failed_child_review_does_not_depend_on_budget_display(self):
        runner = self.make_proposal()
        proposal = json.loads(self.workflow.db.execute("SELECT detail FROM events WHERE task=? "
            "AND kind='completion_proposed' ORDER BY sequence DESC LIMIT 1", (self.lead,)).fetchone()[0])
        self.assertEqual([c["id"] for c in proposal["unreplaced_failed_subtasks"]], [self.dev])
        with self.assertRaisesRegex(WorkflowError, "explicit failed-subtask waivers"):
            self.workflow.finish_task(self.lead, "lead", verifier=completion.accepted_review_check(
                self.workflow, self.lead, "user", runner, "Synthetic technical check"))
        self.workflow.finish_task(self.lead, "lead", verifier=completion.accepted_review_check(
            self.workflow, self.lead, "user", runner, "Synthetic exact waiver", [self.dev]))
        self.assertEqual(self.workflow.task(self.dev, "user")["state"], "failed")
        metrics = self.workflow.metrics(self.workflow.task(self.lead, "user")["chat"], "user")
        self.assertEqual(metrics["goals"]["succeeded"], 1)
        self.assertEqual(metrics["subtasks"]["succeeded"], 0)

    def test_reviewer_only_paths_stay_out_of_model_turns_after_rejection(self):
        runner = self.make_proposal(retry=True)
        runner.review_failed("Synthetic review: clarify the limitations.", reviewer="user")
        runner.run()
        turns = json.dumps([dict(r) for r in self.workflow.db.execute(
            "SELECT * FROM runner_turns WHERE task=?", (self.lead,))])
        self.assertNotIn("private-draft.md", turns)
        with self.assertRaises(WorkflowError):
            self.files.read_text(self.lead, "lead", "private-draft.md")

    def test_only_files_not_offered_in_their_current_version_are_listed(self):
        app = self.files.create_text(self.dev, "dev", "app.py", "print(1)\n")
        self.files.offer_artifact(self.dev, "dev", "app.py", self.lead, expected_sha256=app["sha256"])
        notes = self.files.create_text(self.dev, "dev", "notes.md", "# Notes\n")
        self.files.offer_artifact(self.dev, "dev", "notes.md", self.lead, expected_sha256=notes["sha256"])
        self.files.update_text(self.dev, "dev", "notes.md", "# Notes v2\n", expected_sha256=notes["sha256"])
        self.files.create_text(self.dev, "dev", "tests/test_app.py", "pass\n")
        spec = self.files.create_text(self.lead, "lead", "spec.md", "# Spec\n")
        given = self.files.offer_artifact(self.lead, "lead", "spec.md", self.dev, expected_sha256=spec["sha256"])
        self.files.accept_artifact(self.dev, "dev", given["artifact_id"])  # Received, unchanged: not its own work.
        self.assertEqual(completion.failed_subtask_unoffered_files(self.workflow, self.lead), {})  # Still running.
        self.workflow.finish_task(self.dev, "dev", error="Could not finish the tests")
        self.assertEqual(completion.failed_subtask_unoffered_files(self.workflow, self.lead),
                         {self.dev: ["notes.md", "tests/test_app.py"]})

    def test_the_proposal_records_them_for_the_reviewer_only(self):
        self.files.create_text(self.dev, "dev", "draft.md", "# Draft\n")
        self.workflow.finish_task(self.dev, "dev", error="Ran out of time")
        transport = DeepSeekClient("synthetic", lambda payload, steps=[
            reply(("create_text", {"path": "report.md", "content": "# Report\n"})),
            reply(("submit_for_verification", {"summary": "Wrote report.md myself; the draft subtask failed."}))]:
            steps.pop(0))
        gateway = ToolGateway(self.workflow, self.files, self.lead, "lead", human="user",
                              allowed=["create_text", "submit_for_verification"], max_calls=8)
        runner = TaskRunner(gateway, transport, mode="offline_fixture", constraints=[])
        runner.run()
        (proposal,) = [json.loads(e["detail"]) for e in self.workflow.events(self.lead, "user")
                       if e["kind"] == "completion_proposed"]
        self.assertEqual(proposal["failed_subtask_unoffered_files"], {self.dev: ["draft.md"]})
        prompts = json.dumps([dict(r) for r in self.workflow.db.execute("SELECT * FROM runner_turns WHERE task=?",
                                                                         (self.lead,))])
        self.assertNotIn("draft.md", prompts)  # Disclosure never reaches the parent model's turns.


class WaiverReviewTests(Base):
    """Every review surface shares one acceptance rule (proposed 2026-12-10)."""

    class Runner:
        def status(self):
            return {"runner_state": "awaiting_verification", "protocol_attempts": 1}

    def propose(self):
        self.workflow.finish_task(self.dev, "dev", error="Could not finish")
        self.workflow._event(self.lead, "lead", "completion_proposed", {"summary": "Done without dev",
            "unreplaced_failed_subtasks": completion.unreplaced_failed_subtasks(self.workflow, self.lead)})

    def accept(self, waivers):
        check = completion.accepted_review_check(self.workflow, self.lead, "user", self.Runner(), "Checked", waivers)
        self.workflow.finish_task(self.lead, "lead", verifier=check)

    def test_plain_accept_is_refused_and_exact_waivers_succeed(self):
        self.propose()
        with self.assertRaisesRegex(WorkflowError, "explicit failed-subtask waivers"):
            self.accept(())
        with self.assertRaisesRegex(WorkflowError, "explicit failed-subtask waivers"):
            self.accept(("0" * 32,))
        self.assertEqual(self.workflow.task(self.lead, "user")["state"], "running")  # Refusals roll back.
        self.accept((self.dev,))
        self.assertEqual(self.workflow.task(self.lead, "user")["state"], "succeeded")
        waived = [json.loads(e["detail"])["child"] for e in self.workflow.events(self.lead, "user")
                  if e["kind"] == "failed_subtask_waived"]
        self.assertEqual(waived, [self.dev])

    def test_a_proposal_without_failed_subtasks_needs_no_waiver(self):
        self.workflow.finish_task(self.dev, "dev", verifier=lambda: {"ok": True})
        self.workflow._event(self.lead, "lead", "completion_proposed", {"summary": "Done"})
        self.accept(())
        self.assertEqual(self.workflow.task(self.lead, "user")["state"], "succeeded")

    def test_browser_waiver_input_is_validated(self):
        from agent_lab.web.service import waivers
        self.assertEqual(waivers({}), [])
        self.assertEqual(waivers({"waive_failed_subtasks": ["a"]}), ["a"])
        for bad in ("a", ["a", "a"], [""], [1]):
            with self.assertRaises(WorkflowError):
                waivers({"waive_failed_subtasks": bad})


try:
    import textual  # noqa: F401  The Core CI job deliberately runs without the optional UI.
    HAVE_TEXTUAL = True
except ImportError:
    HAVE_TEXTUAL = False


@unittest.skipUnless(HAVE_TEXTUAL, "Textual is optional; install requirements-tui.txt to run UI checks")
class ReviewChoiceTests(unittest.TestCase):
    def test_only_accept_waive_names_the_disclosed_failures(self):
        from agent_lab.tui.widgets.tasks import review_choice
        self.assertEqual(review_choice(" Accept ", ["c1"]), (True, []))
        self.assertEqual(review_choice("accept   WAIVE", ["c1"]), (True, ["c1"]))
        self.assertEqual(review_choice("accept waive", []), (True, []))
        self.assertEqual(review_choice("Please fix the table", ["c1"]), (False, []))


class BrowserReviewPassThroughTests(unittest.TestCase):
    """Real loopback service; ControlCenter.review is replaced to capture what the browser sends."""
    from tests.test_web_platform import WebPlatformTests as _Web
    setUp, request, create, finish = _Web.setUp, _Web.request, _Web.create, _Web.finish

    def test_waivers_reach_the_shared_review_and_bad_input_is_refused(self):
        from unittest.mock import patch
        from agent_lab.tui.controller import ControlCenter
        id = self.create()
        detail = self.service.view(id)["tasks"][0]
        base = {"action": "review", "task": detail["task"]["id"], "accept": True,
                "confirmation": detail["confirmation"], "text": "Checked the files"}
        with patch.object(ControlCenter, "review", return_value={"ok": True}) as review:
            self.service.mutate(id, dict(base, waive_failed_subtasks=["c1"]))
            self.assertNotIn("error", self.finish(id))
            self.assertEqual(review.call_args.kwargs["waive_failed_subtasks"], ["c1"])
            self.service.mutate(id, base)
            self.assertNotIn("error", self.finish(id))
            self.assertEqual(review.call_args.kwargs["waive_failed_subtasks"], [])
            self.service.mutate(id, dict(base, waive_failed_subtasks="c1"))
            self.assertIn("waiver", self.finish(id)["error"])
            self.assertEqual(review.call_count, 2)


if __name__ == "__main__":
    unittest.main()
