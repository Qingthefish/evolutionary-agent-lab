"""Real UI widgets with synthetic/offline state; never actual human-use evidence."""
from pathlib import Path
import tempfile
import unittest

try:
    from textual.widgets import Select, TextArea
    from agent_lab.tui.app import ControlCenterApp
    from agent_lab.tui.screens.modals import TextPromptScreen
    from agent_lab.tui.controller import ControlCenter
    from test_tui_app import settle
    HAVE_TEXTUAL=True
except ImportError:
    HAVE_TEXTUAL=False


@unittest.skipUnless(HAVE_TEXTUAL,'Optional Textual UI is not installed')
class OperatorInputTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temporary=tempfile.TemporaryDirectory();self.addCleanup(self.temporary.cleanup)
        self.center=ControlCenter(Path(self.temporary.name)/'state');self.addCleanup(self.center.close)
        self.chat=self.center.create_conversation('group',['writer','editor'])
        self.app=ControlCenterApp(self.center,refresh_seconds=0)
        self.app.selected_chat=self.chat

    async def test_multiline_task_is_saved_exactly_and_enter_does_not_start_it(self):
        async with self.app.run_test(size=(100,36)) as pilot:
            await settle(self.app,pilot)
            await pilot.press('ctrl+t');await settle(self.app,pilot)
            self.app.screen.query_one('#task-agent',Select).value='writer'
            field=self.app.screen.query_one('#task-title',TextArea)
            field.load_text('First line');field.focus()
            await pilot.press('ctrl+end','enter');await settle(self.app,pilot)
            self.assertIn('\n',field.text)
            self.assertFalse(self.center.tasks())
            goal='\n请完成以下任务。\n\n| Field | Value |\n|---|---|\n| A | 2 |\nKeep all constraints.\n'
            field.load_text(goal)
            await pilot.click('#create');await settle(self.app,pilot)
            task,=self.center.tasks()
            self.assertEqual((task['title'],task['state']),(goal,'pending'))
            self.assertIsNone(self.center.task_detail(task['id'])['runner'])

    async def test_multiline_response_requires_submit_and_preserves_feedback(self):
        replies=[]
        async with self.app.run_test(size=(100,36)) as pilot:
            await settle(self.app,pilot)
            self.app.push_screen(TextPromptScreen('Fixture feedback','Synthetic prompt',multiline=True),replies.append)
            await settle(self.app,pilot)
            field=self.app.screen.query_one('#prompt-input',TextArea);field.load_text('First point');field.focus()
            await pilot.press('ctrl+end','enter');await settle(self.app,pilot)
            self.assertFalse(replies)
            value='\naccept\nPlease correct both rows before acceptance.\n'
            field.load_text(value)
            await pilot.press('ctrl+enter');await settle(self.app,pilot)
            self.assertEqual(replies,[value])
            self.assertNotEqual(replies[0].strip().lower(),'accept')

    async def test_cancel_and_input_limits_leave_task_state_untouched(self):
        replies=[]
        async with self.app.run_test(size=(100,36)) as pilot:
            await settle(self.app,pilot)
            self.app.push_screen(TextPromptScreen('Fixture response','Synthetic prompt',multiline=True),replies.append)
            await settle(self.app,pilot)
            self.app.screen.query_one('#prompt-input',TextArea).load_text('x'*4097)
            await pilot.click('#submit');await settle(self.app,pilot)
            self.assertFalse(replies)
            await pilot.press('escape');await settle(self.app,pilot)
            self.assertEqual(replies,[None])
            await pilot.press('ctrl+t');await settle(self.app,pilot)
            self.app.screen.query_one('#task-agent',Select).value='writer'
            self.app.screen.query_one('#task-title',TextArea).load_text('中'*22000)
            await pilot.press('ctrl+enter');await settle(self.app,pilot)
            self.assertEqual(type(self.app.screen).__name__,'NewTaskScreen')
            self.assertFalse(self.center.tasks())


if __name__=='__main__':unittest.main()
