"""Source-role delivery through UI controls, using labelled synthetic transport only."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent_lab.document_checks import document_counts
from agent_lab.hkgai import HKGAIHTTP
from agent_lab.runtime import LiveConfig
from agent_lab.tui.controller import ControlCenter

try:
    import textual
    HAVE_TEXTUAL=True
except ImportError:
    HAVE_TEXTUAL=False


class DocumentCountsTests(unittest.TestCase):
    def test_counts_name_the_scope_and_do_not_count_table_or_code_as_prose(self):
        text='# Heading\n\nOne two three.\n\n| Col | Value |\n|---|---|\n| a | b |\n\n```python\nignored = 20\n```\n\n- Four five.\n'
        counts=document_counts(text)
        self.assertEqual(counts['all_whitespace_fields'],len(text.split()))
        self.assertEqual(counts['prose_whitespace_fields'],5)


def reply(ident, name, args):
    return json.dumps({'id':'fixture-reply','model':'synthetic','usage':{'prompt_tokens':5,
        'completion_tokens':2,'total_tokens':7},'choices':[{'finish_reason':'tool_calls',
        'message':{'role':'assistant','content':None,'tool_calls':[{'id':ident,'type':'function',
        'function':{'name':name,'arguments':json.dumps(args)}}]}}]}).encode()


@unittest.skipUnless(HAVE_TEXTUAL,'Optional Textual UI is not installed')
class SourceRoleDeliveryUITests(unittest.IsolatedAsyncioTestCase):
    async def test_run_show_counts_human_review_resume_and_export_with_no_typed_task_ids(self):
        from textual.widgets import Input
        from agent_lab.tui.app import ControlCenterApp
        from tests.test_tui_app import settle
        with tempfile.TemporaryDirectory() as directory:
            center=ControlCenter(Path(directory)/'state',live=LiveConfig(
                model='synthetic',api_key='unused',provider='hkgai',allow_network=True,
                enable_collaboration=True,require_tool_actions=True,
                role_prompts=(('lead_editor','Coordinate and deliver.'),('copy_editor','Review text.'))))
            try:
                chat=center.create_conversation('group',['lead_editor','copy_editor'])
                root=center.create_task(chat,'lead_editor','Write a short Markdown result.')['task']
                exports=[]
                def export():exports.append(root);return Path(directory)/'export'
                app=ControlCenterApp(center,refresh_seconds=0,export_callback=export)
                app.selected_chat=chat;app.selected_task=root
                responses=[reply('write','create_text',{'path':'report.md','content':'# Result\n\nAlpha beta.\n'}),
                           reply('submit','submit_for_verification',{'summary':'Delivered report.md for review.'})]
                with patch.object(HKGAIHTTP,'__call__',side_effect=responses) as provider:
                    async with app.run_test(size=(170,50)) as pilot:
                        await settle(app,pilot);await pilot.press('f3');await settle(app,pilot)
                        await pilot.click('#task-advance');await settle(app,pilot)
                        self.assertEqual(app.tabs.active,'artifacts',
                            f'calls={provider.call_count}; notifications={[n.message for n in app._notifications]}')
                        self.assertEqual(app.selected_task,root)
                        counts=center.document_checks(root)
                        self.assertEqual(counts[0]['prose_whitespace_fields'],2)
                        self.assertTrue(counts[0]['matches_receipt'])
                        await pilot.press('f3');await settle(app,pilot)
                        await pilot.click('#task-review');await settle(app,pilot)
                        self.assertIn('report.md',app.screen.prompt)
                        self.assertIn('| Prose | All fields |',app.screen.prompt)
                        app.screen.query_one('#prompt-input',Input).value='accept'
                        await pilot.click('#submit');await settle(app,pilot)
                        self.assertEqual(center.tasks()[0]['state'],'succeeded')
                        await pilot.click('#task-export');await settle(app,pilot)
                        self.assertEqual(exports,[root])
                    self.assertEqual(provider.call_count,2)
            finally:center.close()
