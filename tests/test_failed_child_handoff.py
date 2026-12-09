"""A failed subtask's unoffered files are disclosed to the human reviewer only (proposed 2026-12-09).

The parent model still cannot see or accept them; this only tells the reviewer they exist, and asks a
subtask that reports a blocker to offer useful partial files first. Scripted transports; no model calls.
"""
import json
from pathlib import Path
import tempfile
import unittest

from agent_lab import completion
from agent_lab.core import Workflow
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


class FailedChildFilesTests(unittest.TestCase):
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

    def test_a_subtask_is_asked_to_offer_partial_files_before_a_blocker(self):
        state = {"phase": "working", "reason": None, "ready": False, "available": 9, "finish_left": 10,
                 "finish_requests": 3, "forced": None, "window_used": 0, "policy": {}, "held_for_other_open_tasks": 0}
        child = json.dumps(completion.contract(self.workflow, self.dev, state, ["report_blocker", "offer_artifact"]))
        root = json.dumps(completion.contract(self.workflow, self.lead, state, ["report_blocker"]))
        self.assertIn("Offer any useful partial file to your parent before it", child)
        self.assertNotIn("Offer any useful partial file", root)


if __name__ == "__main__":
    unittest.main()
