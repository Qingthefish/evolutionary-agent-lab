"""Source-role delivery through UI controls, using labelled synthetic transport only."""
import json
from pathlib import Path
import tempfile
import hashlib
import os
import socket
import subprocess
import sys
import threading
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


class OfflineExportTests(unittest.TestCase):
    def test_snapshot_export_preserves_states_and_records_changed_or_linked_file_omissions(self):
        from agent_lab import Workflow
        from agent_lab.files import FileTools
        from agent_lab.tui.export import export_session
        with tempfile.TemporaryDirectory() as temporary:
            base=Path(temporary);state=base/'state';state.mkdir()
            workflow=Workflow(state/'workflow.sqlite3');files=FileTools(workflow,state/'files')
            try:
                workflow.register_actor('operator','human');workflow.register_actor('writer','agent')
                chat=workflow.create_chat('private',['operator','writer'])
                ids={}
                for name in ['pending','waiting_input','failed','succeeded']:
                    task=workflow.create_task(chat,'operator','writer',name);ids[name]=task
                    files.provide_text(task,'operator','original.txt','Original '+name+'\r\n')
                    if name=='pending':continue
                    workflow.start_task(task,'writer')
                    if name=='waiting_input':workflow.ask_human(task,'writer','operator','Synthetic question, not an actual user request')
                    elif name=='failed':workflow.finish_task(task,'writer',error='Retained fixture failure')
                    else:workflow.finish_task(task,'writer',verifier=files.text_verifier(task,'writer',{'original.txt':'Original succeeded\r\n'}))
                changed=state/'files/tasks'/hashlib.sha256(ids['failed'].encode()).hexdigest()/'original.txt'
                changed.write_text('Unrecorded edit')
                linked=state/'files/tasks'/hashlib.sha256(ids['pending'].encode()).hexdigest()/'original.txt'
                linked.unlink();linked.symlink_to(changed)
            finally:files.close();workflow.close()
            before=hashlib.sha256((state/'workflow.sqlite3').read_bytes()).hexdigest()
            output=export_session(state,base/'export')
            records=json.loads((output/'results.json').read_text())
            self.assertEqual({r['task']['title']:r['task']['state'] for r in records['tasks']},
                             {name:name for name in ids})
            manifest=json.loads((output/'files.json').read_text())
            copied={row['task']:row for row in manifest}
            for name in ['failed','pending']:
                self.assertFalse(copied[ids[name]]['exported'])
                self.assertIn('reason',copied[ids[name]])
                self.assertFalse((output/'files'/ids[name]/'original.txt').exists())
            for name in ['waiting_input','succeeded']:
                raw=(output/'files'/ids[name]/'original.txt').read_bytes()
                self.assertEqual(copied[ids[name]]['sha256'],hashlib.sha256(raw).hexdigest())
            self.assertEqual(hashlib.sha256((state/'workflow.sqlite3').read_bytes()).hexdigest(),before)

    def test_original_role_and_plain_task_exports_need_no_key_docker_or_runtime_rebinding(self):
        from scripts import classroom as c
        from tests.test_role_package import source
        with tempfile.TemporaryDirectory() as temporary:
            base=Path(temporary)
            sock=socket.socket(socket.AF_UNIX);sock.bind(str(base/'docker.sock'))
            self.addCleanup(sock.close)
            config={'model':'synthetic','key_env':'DELIVERY_EXPORT_TEST_KEY', 'credential_file':'absent',
                'docker_host':'unix://'+str(base/'docker.sock'),'python_image':'python@sha256:'+'a'*64}
            goal=base/'goal.txt';goal.write_bytes(b'Keep this original\r\n')
            with patch.dict(os.environ,{'DELIVERY_EXPORT_TEST_KEY':'synthetic-key'}),patch.object(c,'LOCAL',base/'local'):
                plain=c.import_text(config,goal)
                roles=c.import_roles(config,source(base/'roles'))
            sock.close();(base/'docker.sock').unlink()
            for directory in (plain,roles):
                with self.subTest(kind=c.read(directory/'session.json')['kind']):
                    database=directory/'state/workflow.sqlite3'
                    before=hashlib.sha256(database.read_bytes()).hexdigest()
                    with patch.dict(os.environ,{},clear=True), \
                            patch.object(c,'session_live',side_effect=AssertionError('Export must not rebuild runtime')), \
                            patch.object(HKGAIHTTP,'__call__',side_effect=AssertionError('No provider request')):
                        exported=c.export_text(config,directory)
                    result=c.read(exported/'results.json')
                    self.assertEqual(result['tasks'][0]['task']['state'],'pending')
                    self.assertEqual(hashlib.sha256(database.read_bytes()).hexdigest(),before)
                    task=c.read(directory/'session.json')['task']
                    raw=(exported/'files'/task/'inputs/teacher-goal.txt').read_bytes()
                    if directory==plain:self.assertEqual(raw,b'Keep this original\r\n')
                    manifest=c.read(exported/'files.json')
                    self.assertEqual(manifest[0]['sha256'],hashlib.sha256(raw).hexdigest())
                    self.assertTrue(manifest[0]['exported'])
                    cli=subprocess.run([sys.executable,str(Path(c.__file__)), '--settings',str(base/'missing-settings.json'),
                        'export','--directory',str(directory)],capture_output=True,text=True,
                        env={'PATH':os.defpath,'PYTHONNOUSERSITE':'1'},timeout=10)
                    self.assertEqual(cli.returncode,0,cli.stderr)
                    self.assertTrue((Path(cli.stdout.strip())/'files.json').is_file())


def reply(ident, name, args):
    return json.dumps({'id':'fixture-reply','model':'synthetic','usage':{'prompt_tokens':5,
        'completion_tokens':2,'total_tokens':7},'choices':[{'finish_reason':'tool_calls',
        'message':{'role':'assistant','content':None,'tool_calls':[{'id':ident,'type':'function',
        'function':{'name':name,'arguments':json.dumps(args)}}]}}]}).encode()


@unittest.skipUnless(HAVE_TEXTUAL,'Optional Textual UI is not installed')
class SourceRoleDeliveryUITests(unittest.IsolatedAsyncioTestCase):
    async def test_review_loading_keeps_ui_responsive_and_discards_a_changed_task_selection(self):
        from agent_lab.tui.app import ControlCenterApp
        from tests.test_tui_app import settle
        with tempfile.TemporaryDirectory() as directory:
            center=ControlCenter(Path(directory)/'state')
            gate=threading.Event();started=threading.Event()
            timer=threading.Timer(3,gate.set)
            try:
                chat=center.create_conversation('private',['writer'])
                task=center.create_task(chat,'writer','Original selection')['task']
                other=center.create_task(chat,'writer','Later selection')['task']
                app=ControlCenterApp(center,refresh_seconds=0);app.selected_task=task
                async with app.run_test(size=(170,50)) as pilot:
                    await settle(app,pilot);await pilot.press('f3');await settle(app,pilot)
                    blocked=center.submit(lambda b:(started.set(),gate.wait(5)))
                    for _ in range(40):
                        if started.is_set():break
                        await pilot.pause(.01)
                    self.assertTrue(started.is_set());timer.start()
                    await pilot.click('#task-review')
                    self.assertFalse(gate.is_set(),'Review blocked the event loop behind the backend call')
                    await pilot.press('f4')
                    self.assertEqual(app.tabs.active,'artifacts')
                    app.selected_task=other;gate.set();await settle(app,pilot)
                    self.assertEqual(type(app.screen).__name__,'Screen')
                    self.assertFalse(any(e['kind']=='human_review_recorded' for e in center.recent_events()))
                    blocked.result(timeout=1)
            finally:gate.set();timer.cancel();center.close()

    async def test_synthetic_question_approval_review_restart_and_actual_export_remain_distinct(self):
        from textual.widgets import DataTable, TextArea
        from scripts import classroom as c
        from agent_lab.tui.app import ControlCenterApp
        from tests.test_tui_app import settle
        with tempfile.TemporaryDirectory() as directory:
            base=Path(directory);state=base/'state'
            live=LiveConfig(model='synthetic',api_key='unused',provider='hkgai',allow_network=True,
                            enable_delete=True,require_tool_actions=True)
            center=ControlCenter(state,live=live)
            try:
                chat=center.create_conversation('private',['writer'])
                task=center.create_task(chat,'writer','Synthetic note after an operator language choice')['task']
                c.write(base/'session.json',{'kind':'text','chat':chat,'task':task})
                responses=[reply('question','ask_human',{'prompt':'Synthetic fixture: English or Chinese?'}),
                    reply('report','create_text',{'path':'report.md','content':'# Result\n\nEnglish result.\n'}),
                    reply('scratch','create_text',{'path':'scratch.txt','content':'Temporary fixture\n'}),
                    reply('delete','delete_text',{'path':'scratch.txt','expected_sha256':hashlib.sha256(b'Temporary fixture\n').hexdigest()}),
                    reply('submit','submit_for_verification',{'summary':'report.md ready; exact scratch deletion verified.'})]
                app=ControlCenterApp(center,refresh_seconds=0);app.selected_task=task;app.selected_chat=chat
                with patch.object(HKGAIHTTP,'__call__',side_effect=responses) as provider:
                    async with app.run_test(size=(170,50)) as pilot:
                        await settle(app,pilot);await pilot.press('f3');await settle(app,pilot)
                        await pilot.click('#task-advance');await settle(app,pilot)
                        self.assertEqual(app.tabs.active,'approvals')
                        question=center.requests(pending_only=True)[0]
                        table=app.panes['approvals'].query_one('#approvals-pending',DataTable)
                        table.move_cursor(row=table.get_row_index(question['id']))
                        await pilot.click('#approval-answer');await settle(app,pilot)
                        app.screen.query_one('#prompt-input',TextArea).load_text('English')
                        await pilot.click('#submit');await settle(app,pilot)
                        approval=center.requests(pending_only=True)[0]
                        self.assertEqual(approval['kind'],'approval')
                        table.move_cursor(row=table.get_row_index(approval['id']));await pilot.pause()
                        await pilot.click('#approval-approve');await pilot.pause();await pilot.click('#confirm')
                        await settle(app,pilot)
                        self.assertEqual(center.request_detail(approval['id'])['status'],'granted_awaiting_release')
                        self.assertEqual(center.read_file(task,'scratch.txt')['content'],'Temporary fixture\n')
                        table.move_cursor(row=table.get_row_index(approval['id']))
                        await pilot.click('#approval-release');await pilot.pause();await pilot.click('#confirm')
                        await settle(app,pilot)
                        receipt=center.request_detail(approval['id'])
                        self.assertEqual(receipt['outcome']['kind'],'file_deleted')
                        self.assertEqual(app.tabs.active,'artifacts')
                        self.assertEqual(center.task_detail(task)['runner']['status'],'awaiting_verification')
                        await pilot.press('f3');await settle(app,pilot)
                        await pilot.click('#task-review');await settle(app,pilot)
                        self.assertIn(task,app.screen.prompt)
                        app.screen.query_one('#prompt-input',TextArea).load_text('accept')
                        await pilot.click('#submit');await settle(app,pilot)
                        self.assertEqual(center.task_detail(task)['task']['state'],'succeeded')
                    self.assertEqual(provider.call_count,5)
                center.close()
                center=ControlCenter(state,live=live)
                app=ControlCenterApp(center,refresh_seconds=0);app.selected_task=task
                with patch.object(HKGAIHTTP,'__call__',side_effect=AssertionError('No model request on reopen or export')):
                    async with app.run_test(size=(170,50)) as pilot:
                        await settle(app,pilot);await pilot.press('f3');await settle(app,pilot)
                        await pilot.click('#task-export');await settle(app,pilot)
                exports=list(base.glob('state-export-*'))
                self.assertEqual(len(exports),1)
                results=c.read(exports[0]/'results.json')
                self.assertEqual(results['tasks'][0]['task']['state'],'succeeded')
                self.assertEqual((exports[0]/'files'/task/'report.md').read_bytes(),b'# Result\n\nEnglish result.\n')
                self.assertFalse((exports[0]/'files'/task/'scratch.txt').exists())
                kinds=[e['kind'] for e in center.recent_events()]
                self.assertEqual(kinds.count('human_review_recorded'),1)
                self.assertEqual(kinds.count('human_responded'),2)
            finally:center.close()

    async def test_late_file_reads_cannot_replace_a_newer_path_or_task_and_failures_clear_content(self):
        from textual.widgets import Select, Static, Markdown
        from agent_lab.core import WorkflowError
        from agent_lab.tui.app import ControlCenterApp
        from tests.test_tui_app import settle
        with tempfile.TemporaryDirectory() as directory:
            center=ControlCenter(Path(directory)/'state')
            release=threading.Event()
            try:
                chat=center.create_conversation('private',['writer'])
                task=center.create_task(chat,'writer','Two files')['task']
                empty=center.create_task(chat,'writer','Empty task')['task']
                for name in ['a.md','b.md']:
                    center.call(lambda b,n=name:b.files.provide_text(task,b.human,n,'# Content '+n+'\n'))
                app=ControlCenterApp(center,refresh_seconds=0);app.selected_task=task
                original=center.read_file
                async with app.run_test(size=(170,50)) as pilot:
                    await settle(app,pilot);await pilot.press('f4');await settle(app,pilot)
                    pane=app.panes['artifacts'];meta=pane.query_one('#artifact-meta',Static)
                    for switch_task in [False,True]:
                        started=threading.Event();release.clear()
                        def delayed(selected,path):
                            if path=='a.md':started.set();release.wait(5)
                            return original(selected,path)
                        with patch.object(center,'read_file',side_effect=delayed):
                            pane._open('a.md')
                            for _ in range(40):
                                if started.is_set():break
                                await pilot.pause(.01)
                            self.assertTrue(started.is_set())
                            if switch_task:
                                pane.query_one('#artifact-task',Select).value=empty
                            else:pane._open('b.md')
                            for _ in range(40):
                                if (pane.shown_task==empty if switch_task else 'b.md' in str(meta.render())):break
                                await pilot.pause(.01)
                            release.set();await settle(app,pilot)
                            if switch_task:self.assertNotIn('a.md',str(meta.render()))
                            else:
                                self.assertIn('b.md',str(meta.render()))
                                pane.refresh_data();await settle(app,pilot)
                                self.assertIn('b.md',str(meta.render()))
                    pane.query_one('#artifact-task',Select).value=task;await settle(app,pilot)
                    pane._open('b.md');await settle(app,pilot)
                    self.assertTrue(pane.query_one('#artifact-markdown',Markdown).display)
                    with patch.object(center,'read_file',side_effect=WorkflowError('Fixture file unavailable')):
                        pane._open('b.md');await settle(app,pilot)
                    self.assertIn('Fixture file unavailable',str(meta.render()))
                    self.assertFalse(pane.query_one('#artifact-markdown',Markdown).display)
                    self.assertFalse(str(pane.query_one('#artifact-viewer',Static).render()))
                    pane._open('b.md');await settle(app,pilot)
                    with patch.object(center,'files',side_effect=WorkflowError('Fixture list unavailable')):
                        pane.refresh_data();await settle(app,pilot)
                    self.assertIn('File list unavailable',str(meta.render()))
                    self.assertFalse(pane.query_one('#artifact-markdown',Markdown).display)
            finally:release.set();center.close()

    async def test_switch_to_an_empty_task_clears_the_previous_file_preview(self):
        from textual.widgets import Select, Static
        from agent_lab.tui.app import ControlCenterApp
        from tests.test_tui_app import settle
        with tempfile.TemporaryDirectory() as directory:
            center=ControlCenter(Path(directory)/'state')
            try:
                chat=center.create_conversation('private',['writer'])
                first=center.create_task(chat,'writer','First file')['task']
                empty=center.create_task(chat,'writer','No files')['task']
                center.call(lambda b:b.files.provide_text(first,b.human,'report.md','# Result A\n'))
                app=ControlCenterApp(center,refresh_seconds=0);app.selected_task=first
                async with app.run_test(size=(170,50)) as pilot:
                    await settle(app,pilot);await pilot.press('f4');await settle(app,pilot)
                    pane=app.panes['artifacts'];pane._open('report.md');await settle(app,pilot)
                    self.assertIn('report.md',str(pane.query_one('#artifact-meta',Static).render()))
                    pane.query_one('#artifact-task',Select).value=empty
                    await settle(app,pilot)
                    self.assertNotIn('report.md',str(pane.query_one('#artifact-meta',Static).render()))
            finally:center.close()

    async def test_run_show_counts_human_review_resume_and_export_with_no_typed_task_ids(self):
        from textual.widgets import TextArea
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
                        app.screen.query_one('#prompt-input',TextArea).load_text('accept')
                        await pilot.click('#submit');await settle(app,pilot)
                        self.assertEqual(center.tasks()[0]['state'],'succeeded')
                        await pilot.click('#task-export');await settle(app,pilot)
                        self.assertEqual(exports,[root])
                    self.assertEqual(provider.call_count,2)
            finally:center.close()
