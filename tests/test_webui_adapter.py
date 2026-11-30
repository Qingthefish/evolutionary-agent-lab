"""OpenAI-compatible chat adapter prototype over the classroom platform (proposed 2026-11-27).

Real loopback HTTP to the adapter and a scripted provider transport; no model calls.
"""
import json
from pathlib import Path
import socket
import tempfile
import threading
import unittest
from unittest.mock import patch
import urllib.error
import urllib.request

from scripts import classroom as c
from scripts import webui_adapter as w
from agent_lab.hkgai import HKGAIHTTP


import itertools
_IDS = itertools.count()


def tool_reply(*calls):
    return json.dumps({"id": "r", "model": "synthetic", "usage": {"prompt_tokens": 5, "completion_tokens": 2,
        "total_tokens": 7}, "choices": [{"finish_reason": "tool_calls", "message": {"role": "assistant", "content": None,
        "tool_calls": [{"id": f"c{next(_IDS)}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}
                       for i, (name, args) in enumerate(calls)]}}]}).encode()


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.bind(str(base / "docker.sock"))
        self.addCleanup(self.sock.close)
        self.config = config = {"model": "test-no-real-provider", "key_env": "CLASSROOM_TEST_KEY", "credential_file": "not-used",
                  "docker_host": "unix://" + str(base / "docker.sock"), "python_image": "python@sha256:" + "a" * 64}
        for p in (patch.dict("os.environ", {"CLASSROOM_TEST_KEY": "synthetic-test-key"}),
                  patch.object(c, "LOCAL", base / "local"), patch.object(w, "POLL_SECONDS", 0.05)):
            p.start(); self.addCleanup(p.stop)
        self.token = w.adapter_token()
        self.server = w.ThreadingHTTPServer(("127.0.0.1", 0), w.make_handler(w.Platform(config), self.token))
        thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        thread.start()
        self.addCleanup(lambda: (self.server.shutdown(), self.server.server_close(), thread.join()))
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/v1"
        self.replies = []
        transport = patch.object(HKGAIHTTP, "__call__", side_effect=lambda payload: self.replies.pop(0))
        transport.start(); self.addCleanup(transport.stop)

    def request(self, path, body=None, token=None, chat_id=None):
        data = None if body is None else json.dumps(body).encode()
        headers = {"Authorization": "Bearer " + (self.token if token is None else token), "Content-Type": "application/json"}
        if chat_id:
            headers["X-OpenWebUI-Chat-Id"] = chat_id
        req = urllib.request.Request(self.url + path, data=data, method="POST" if body else "GET", headers=headers)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=20) as response:
            return response.read().decode()

    def chat(self, *texts, stream=True, chat_id=None):
        messages = []
        for i, text in enumerate(texts):
            messages.append({"role": "user", "content": text})
            if i < len(texts) - 1:
                messages.append({"role": "assistant", "content": "(earlier reply)"})
        raw = self.request("/chat/completions", {"model": w.MODEL_ID, "messages": messages, "stream": stream},
                           chat_id=chat_id)
        if not stream:
            return json.loads(raw)["choices"][0]["message"]["content"]
        out, self.thought = [], []
        for line in raw.splitlines():
            if line.startswith("data: ") and line != "data: [DONE]":
                delta = json.loads(line[6:])["choices"][0]["delta"]
                out.append(delta.get("content", ""))
                self.thought.append(delta.get("reasoning_content", ""))
        self.assertTrue(raw.rstrip().endswith("data: [DONE]"))
        # Progress streams in the reasoning panel; tests read it before the visible card.
        return "".join(self.thought) + "".join(out)

    def test_models_require_the_token(self):
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.request("/models", token="wrong")
        self.assertEqual(caught.exception.code, 401)
        self.assertIn(w.MODEL_ID, self.request("/models"))

    def test_ui_background_tasks_create_no_goal_and_send_no_request(self):
        reply = self.chat("### Task:\nGenerate a concise title for the chat history.", stream=False)
        self.assertEqual(json.loads(reply), {"title": "Agent Lab task"})
        self.assertFalse((c.LOCAL / "webui-sessions.json").exists())

    def test_import_run_review_in_chat_and_html_shown_for_rendering(self):
        goal = "Make a one-page HTML status report."
        html = "<!doctype html><h1>Status</h1>"
        self.replies += [tool_reply(("create_text", {"path": "report.html", "content": html})),
                         tool_reply(("submit_for_verification", {"summary": "Wrote report.html, a one-page status report."}))]
        first = self.chat(goal)
        self.assertIn("已导入原题", first)
        self.assertIn("等你检查", first)
        self.assertIn("```html\n" + html, first)  # Rendered as an artifact by the chat UI.
        self.assertIn("report.html", self.chat(goal, "status"))  # Status does not advance or call the provider.
        shown = self.chat(goal, "status", "show report.html")
        self.assertIn(html, shown)
        done = self.chat(goal, "status", "show report.html", "accept")
        self.assertIn("已通过", done)
        self.assertIn("目标状态：succeeded", done)
        self.assertEqual(self.replies, [])  # Exactly the scripted provider replies were used.
        sessions = json.loads((c.LOCAL / "webui-sessions.json").read_text())
        self.assertEqual(len(sessions), 1)  # One chat, one platform goal.

    def test_feedback_returns_the_proposal_with_the_operators_words(self):
        goal = "Write notes.md."
        self.replies += [tool_reply(("create_text", {"path": "notes.md", "content": "draft"})),
                         tool_reply(("submit_for_verification", {"summary": "Wrote notes.md with the draft notes."})),
                         tool_reply(("submit_for_verification", {"summary": "Revised notes.md after the feedback."}))]
        self.chat(goal)
        returned = self.chat(goal, "Please add a heading.")
        self.assertIn("已退回修改", returned)
        self.assertIn("目标状态：running", returned)
        self.assertEqual(self.replies, [])
        directory = Path(json.loads((c.LOCAL / "webui-sessions.json").read_text()).popitem()[1]["directory"])
        import sqlite3
        db = sqlite3.connect(directory / "state" / "workflow.sqlite3")
        feedback = [json.loads(r[0]) for r in db.execute("SELECT detail FROM events WHERE kind='human_review_recorded'")]
        db.close()
        self.assertEqual(feedback[0]["feedback"], "Please add a heading.")

    def test_forwarded_chat_ids_keep_identical_first_messages_as_separate_goals(self):
        goal = "Write a.md."
        for _ in range(2):
            self.replies += [tool_reply(("create_text", {"path": "a.md", "content": "x"})),
                             tool_reply(("submit_for_verification", {"summary": "Wrote a.md with the requested text."}))]
        self.assertIn("已导入原题", self.chat(goal, chat_id="chat-one"))
        self.assertIn("已导入原题", self.chat(goal, chat_id="chat-two"))  # Not attached to chat-one's goal.
        sessions = json.loads((c.LOCAL / "webui-sessions.json").read_text())
        self.assertEqual(set(sessions), {"chat:chat-one", "chat:chat-two"})
        self.assertNotEqual(sessions["chat:chat-one"], sessions["chat:chat-two"])
        self.assertNotIn("已导入原题", self.chat(goal, "status", chat_id="chat-one"))

    def finish(self, goal, chat_id, path="a.md"):
        self.replies += [tool_reply(("create_text", {"path": path, "content": "result"})),
                         tool_reply(("submit_for_verification", {"summary": f"Wrote {path} with the requested result."}))]
        self.chat(goal, chat_id=chat_id)
        return self.chat(goal, "通过", chat_id=chat_id)

    def test_help_and_environment_check_answer_without_creating_a_goal_or_calling_the_model(self):
        self.assertIn("下一题：", self.chat("帮助", chat_id="h"))
        report = self.chat("环境检查", chat_id="h")
        self.assertIn("零模型调用", report)
        self.assertIn("Docker socket", report)
        self.assertNotIn("synthetic-test-key", report)
        self.assertFalse((c.LOCAL / "webui-sessions.json").exists())
        self.assertNotIn("批准", self.chat("帮助", chat_id="h"))  # No approval actions on this path.

    def test_continue_last_attaches_a_terminal_import_with_its_attachment(self):
        goal, data = c.LOCAL.parent / "goal.txt", c.LOCAL.parent / "rooms.csv"
        goal.write_text("Summarise the supplied rooms.\n"); data.write_text("room,capacity\nAurora,4\n")
        directory = c.import_text(self.platform_config(), goal, [data])
        attached = self.chat("继续上次", chat_id="t")
        self.assertIn("已接上 Terminal 导入的现场", attached)
        self.assertIn(directory.name, attached)
        self.assertIn("inputs/01-rooms.csv", self.chat("继续上次", "文件", chat_id="t"))
        self.assertIn("另一个网页对话", self.chat("继续上次", chat_id="other"))  # One web chat per session.
        self.assertEqual(self.replies, [])  # Attaching and listing make no model request.

    def test_files_log_conversation_export_and_unknown_text_after_a_goal(self):
        done = self.finish("Write a.md.", "f")
        self.assertIn("目标状态：succeeded", done)
        self.assertIn("a.md", self.chat("Write a.md.", "文件", chat_id="f"))
        self.assertIn("human_review_recorded", self.chat("Write a.md.", "日志", chat_id="f"))
        self.assertIn("群聊最近", self.chat("Write a.md.", "对话", chat_id="f"))
        exported = self.chat("Write a.md.", "导出", chat_id="f")
        self.assertIn("已导出", exported)
        self.assertNotIn("进行中", exported)
        self.assertIn("没有识别这条指令", self.chat("Write a.md.", "hello?", chat_id="f"))
        self.assertEqual(self.replies, [])

    def test_next_goal_runs_in_the_same_group_with_its_own_tree(self):
        self.finish("Write a.md.", "n")
        self.replies += [tool_reply(("create_text", {"path": "b.md", "content": "second"})),
                         tool_reply(("submit_for_verification", {"summary": "Wrote b.md for the second task."}))]
        second = self.chat("Write a.md.", "下一题：Write b.md.", chat_id="n")
        self.assertIn("已在同一群组发布下一题", second)
        self.assertIn("b.md", second)
        self.assertNotIn("a.md", second.split("已在同一群组发布下一题")[1])  # Only the new goal's tree is shown.
        binding = json.loads((c.LOCAL / "webui-sessions.json").read_text())["chat:n"]
        import sqlite3
        db = sqlite3.connect(Path(binding["directory"]) / "state" / "workflow.sqlite3")
        roots = db.execute("SELECT id,chat FROM tasks WHERE parent IS NULL ORDER BY rowid").fetchall()
        db.close()
        self.assertEqual(len(roots), 2)
        self.assertEqual(roots[0][1], roots[1][1])  # Same group conversation.
        self.assertEqual(binding["root"], roots[1][0])
        self.assertIn("还没结束", self.chat("Write a.md.", "下一题：Write c.md.", chat_id="n"))

    def platform_config(self):
        return self.config

    def test_agent_markdown_tables_are_rendered_not_fenced_or_nested(self):
        table = "| File | Purpose |\n|------|---------|\n| `a.py` | Core |"
        self.replies += [tool_reply(("post_message", {"body": "Summary:\n\n" + table})),
                         tool_reply(("create_text", {"path": "README.md", "content": "# Guide\n\n" + table + "\n"})),
                         tool_reply(("submit_for_verification", {"summary": "Wrote README.md with the file table."}))]
        review = self.chat("Write README.md.", chat_id="md")
        self.assertIn("<details open>\n<summary>README.md", review)  # Shown rendered for the review.
        self.assertIn("# Guide\n\n" + table, review)
        shown = self.chat("Write README.md.", "查看 README.md", chat_id="md")
        self.assertIn(table, shown)
        self.assertNotIn("```md", shown)
        feed = self.chat("Write README.md.", "对话", chat_id="md")
        self.assertIn("\n\n---\n\nSummary:\n\n" + table, feed)
        self.assertNotIn("- **", feed)  # Not nested in a list item, where tables do not render.
        self.assertEqual(self.replies, [])

    def test_progress_uses_the_reasoning_panel_and_cards_offer_safe_buttons(self):
        self.replies += [tool_reply(("create_text", {"path": "a.md", "content": "x"})),
                         tool_reply(("submit_for_verification", {"summary": "Wrote a.md as requested."}))]
        visible = self.chat("Write a.md.", chat_id="p")
        self.assertIn("已导入原题", "".join(self.thought))
        self.assertNotIn("已导入原题", visible.split("".join(self.thought), 1)[1])  # Not in the visible card.
        self.assertIn("等你检查：", visible)
        self.assertIn("![](/static/agentlab/icons/coordinator.svg)", visible)  # Designed icons, not emoji.
        emoji = __import__("re").compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]")
        self.assertIsNone(emoji.search(visible + "".join(self.thought)))
        self.assertIn("| 任务 | 角色 | 状态 |", visible)
        history = "### Task:\nPredict follow ups\n<chat_history>\nASSISTANT: " + visible + "\n</chat_history>"
        buttons = json.loads(self.chat(history, stream=False))["follow_ups"]
        self.assertEqual(buttons[0], "状态")  # The pre-filled first suggestion is never a decision.
        self.assertIn("通过", buttons)
        self.assertEqual(w.follow_ups_for("ASSISTANT: ###  任务完成\n\nok"), ["导出", "文件", "日志"])
        self.assertEqual(w.follow_ups_for("###  等你检查：x\n...\n### ![](a.svg) 网络或服务中断\n"), ["状态", "重发"])
        # A tapped button sends its icon too; it is the same command.
        self.assertIn("等你检查：", self.chat("Write a.md.", "状态", chat_id="p"))
        self.assertIn("已通过", self.chat("Write a.md.", "状态", "通过", chat_id="p"))
        icons = {p.stem for p in (Path(w.PROJECT) / "ui" / "icons").glob("*.svg")}
        used = set(__import__("re").findall(r"""(?:card_)?icon\(['"]([a-z-]+)['"]""", Path(w.__file__).read_text()))
        self.assertGreater(len(used), 15)
        used |= set(w.ROLE_ICONS.values()) | set(w.FILE_ICONS.values()) | {n for n, _ in w.STATE_BADGES.values()}
        used |= {n for n, _ in w.EVENT_NAMES.values()} | {"agent", "file", "log"}
        self.assertLessEqual(used, icons)  # Every referenced icon exists.
        self.assertIn("Agent Lab 课堂平台", self.request("/models"))


if __name__ == "__main__":
    unittest.main()
