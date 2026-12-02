"""Agent-written Markdown is rendered in the console UI (proposed 2026-11-29).

Agents' Markdown tables appeared as raw '| a | b |' lines in the conversation feed and
question dialogs. Multi-line agent text is now rendered as Markdown; single-line text is
unchanged and Rich markup in agent text is still not interpreted.
"""
import io
from pathlib import Path
import tempfile
import unittest

from agent_lab.tui.models import agent_text

try:
    from rich.console import Console
    HAVE_RICH = True
except ImportError:  # Rich ships with the optional console UI dependency.
    HAVE_RICH = False
try:
    import textual  # noqa: F401
    HAVE_TEXTUAL = True
except ImportError:
    HAVE_TEXTUAL = False

TABLE = "| File | Purpose |\n|------|---------|\n| a.py | Core |"


def rendered(value, width=60):
    console = Console(file=io.StringIO(), width=width, color_system=None)
    console.print(value)
    return console.file.getvalue()


@unittest.skipUnless(HAVE_RICH, "Rich is installed with the optional console UI; install requirements-tui.txt")
class AgentTextTests(unittest.TestCase):
    def test_multi_line_tables_render_without_raw_pipes(self):
        out = rendered(agent_text("Summary:\n\n" + TABLE))
        self.assertIn("Purpose", out)
        self.assertNotIn("| File |", out)
        self.assertNotIn("|------|", out)

    def test_single_line_text_and_markup_stay_literal(self):
        self.assertEqual(rendered(agent_text("[b]not bold[/] | a | b")).strip(), "[b]not bold[/] | a | b")


@unittest.skipUnless(HAVE_TEXTUAL, "Textual is optional; install requirements-tui.txt to run UI checks")
class ConversationFeedTests(unittest.IsolatedAsyncioTestCase):
    async def test_group_message_table_is_rendered_in_the_feed(self):
        from textual.widgets import RichLog
        from agent_lab.tui.app import ControlCenterApp
        from agent_lab.tui.controller import ControlCenter
        from tests.test_tui_app import settle
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        center = ControlCenter(Path(directory.name) / "session")
        self.addCleanup(center.close)
        app = ControlCenterApp(center, refresh_seconds=0)
        async with app.run_test(size=(160, 48)) as pilot:
            await settle(app, pilot)
            agents = [a["id"] for a in center.actors() if a["kind"] == "agent"]
            chat = center.create_conversation("group", agents[:1])
            center.post_message(chat["id"] if isinstance(chat, dict) else chat, "Summary:\n\n" + TABLE)
            app.select_chat(chat["id"] if isinstance(chat, dict) else chat)
            await pilot.press("f2")
            await settle(app, pilot)
            log = app.panes["conversations"].query_one("#conversation-feed", RichLog)
            text = "\n".join(line.text for line in log.lines)
        self.assertIn("Purpose", text)
        self.assertNotIn("| File |", text)


if __name__ == "__main__":
    unittest.main()
