"""Saved synthetic workflows: never live-model or genuine human-use evidence."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent_lab import Workflow
from agent_lab.deepseek import DeepSeekClient, ProviderError
from agent_lab.files import FileTools
from agent_lab.gateway import ToolGateway
from agent_lab.runner import TaskRunner
from agent_lab.tui.export import export_session
from test_runner import Script, response


class DeliveryReportTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.state = self.base/'state'; self.state.mkdir()
        self.now = 1000.0
        self.w = Workflow(self.state/'workflow.sqlite3', clock=lambda: self.now)
        self.addCleanup(self.w.close)
        for actor, kind in [('operator','human'),('lead','agent'),('worker','agent')]:
            self.w.register_actor(actor,kind)
        self.files = FileTools(self.w,self.state/'files');self.addCleanup(self.files.close)
        self.chat = self.w.create_chat('group',['operator','lead','worker'])
        self.root = self.w.create_task(self.chat,'operator','lead','Synthetic main result')
        self.w.start_task(self.root,'lead')
        self.files.create_text(self.root,'lead','report [draft] #1.md','Synthetic original result\n')

    def runner(self,script):
        gateway=ToolGateway(self.w,self.files,self.root,'lead',human='operator',allowed=('read_text',))
        return TaskRunner(gateway,DeepSeekClient('synthetic',script),mode='offline_fixture',constraints=[])

    def export(self,at=1030):
        before=(self.state/'workflow.sqlite3').read_bytes()
        with patch('agent_lab.tui.export.time.time',return_value=at):
            output=export_session(self.state,self.base/'export')
        self.assertEqual((self.state/'workflow.sqlite3').read_bytes(),before)
        return output,json.loads((output/'summary.json').read_text())

    def test_checked_child_and_parent_proposal_are_not_a_completed_main_task(self):
        self.now=1005
        child=self.w.create_task(self.chat,'lead','worker','Synthetic checked child',parent=self.root)
        self.w.start_task(child,'worker')
        self.now=1006;question=self.w.ask_human(child,'worker','operator','Synthetic fixture choice?')
        self.now=1008;self.w.respond(question,'operator',answer='Synthetic fixture answer')
        self.now=1010;self.w.finish_task(child,'worker',checks={'fixture':True})
        self.now=1020;self.runner(Script([response()])).step()
        output,summary=self.export()
        self.assertEqual((summary['roots']['succeeded'],summary['roots']['expected'],summary['roots']['completion_fraction']),(0,1,0))
        self.assertEqual((summary['subtasks']['succeeded'],summary['subtasks']['expected']),(1,1))
        root=next(t for t in summary['tasks'] if t['id']==self.root)
        checked=next(t for t in summary['tasks'] if t['id']==child)
        self.assertIsNone(root['final_duration_seconds'])
        self.assertEqual((root['elapsed_seconds'],root['duration_kind']),(30,'elapsed_so_far'))
        self.assertEqual((checked['final_duration_seconds'],checked['human_wait_seconds']),(5,2))
        self.assertEqual([p['kind'] for p in summary['pending']],['awaiting_verification'])
        self.assertEqual(summary['evidence_class'],'synthetic_offline_fixture')
        self.assertFalse(summary['benchmark_valid'])
        self.assertEqual(summary['export_generation_calls'],0)
        text=(output/'SUMMARY.md').read_text()
        self.assertIn('0/1 (0.0%)',text)
        self.assertIn('elapsed_so_far',text)
        self.assertIn('report%20%5Bdraft%5D%20%231.md',text)
        self.assertEqual(self.w.task(self.root,'operator')['state'],'running')

    def test_failed_cancelled_and_pending_roots_stay_in_the_denominator(self):
        self.now=1015;self.w.finish_task(self.root,'lead',checks={'fixture':True})
        failed=self.w.create_task(self.chat,'operator','lead','Synthetic failure')
        self.w.start_task(failed,'lead');self.w.finish_task(failed,'lead',error='Synthetic retained failure')
        self.w.create_task(self.chat,'operator','lead','Synthetic not started')
        cancelled=self.w.create_task(self.chat,'operator','lead','Synthetic denial')
        self.w.start_task(cancelled,'lead')
        request=self.w.ask_human(cancelled,'lead','operator','Synthetic critical action',action={'operation':'fixture'})
        self.w.respond(request,'operator',approve=False)
        _,summary=self.export(at=9000)
        self.assertEqual(summary['roots']['states'],{'cancelled':1,'failed':1,'pending':1,'succeeded':1})
        self.assertEqual(summary['roots']['completion_fraction'],.25)
        root=next(t for t in summary['tasks'] if t['id']==self.root)
        self.assertEqual((root['duration_kind'],root['final_duration_seconds']),('final',15))
        self.assertFalse(summary['pending'])  # A cancelled task cannot acquire a new answer/release.

    def test_success_after_explicit_handoff_is_assisted(self):
        self.w._event(self.root,'operator','operator_delivery_only',{'reason':'Stop testing'})
        self.w.finish_task(self.root,'lead',checks={'synthetic':True})
        output,summary=self.export()
        self.assertEqual(summary['tasks'][0]['outcome'],'completed with operator assistance')
        self.assertIn('completed with operator assistance',(output/'SUMMARY.md').read_text())

    def test_genuine_response_and_release_boundaries_are_not_collapsed(self):
        request=self.w.ask_human(self.root,'lead','operator','Synthetic exact-action request',action={'operation':'fixture'})
        self.w.respond(request,'operator',approve=True)
        _,summary=self.export()
        self.assertEqual([(p['kind'],p['status'],p['responder']) for p in summary['pending']],
                         [('approval','granted_awaiting_release','operator')])
        self.assertEqual(self.w.db.execute('SELECT consumed FROM requests WHERE id=?',(request,)).fetchone()[0],0)

    def test_pending_question_still_names_the_addressed_human(self):
        self.w.ask_human(self.root,'lead','operator','Synthetic unanswered choice?')
        _,summary=self.export()
        self.assertEqual([(p['kind'],p['status'],p['responder']) for p in summary['pending']],
                         [('clarification','pending','operator')])
        self.assertEqual(self.w.task(self.root,'operator')['state'],'waiting_input')

    def test_unknown_provider_usage_is_not_reported_as_known_zero(self):
        def failed(payload):
            raise ProviderError('Synthetic uncertain transport',kind='connection_closed',phase='opening')
        self.runner(failed).step()
        _,summary=self.export()
        self.assertEqual(summary['model_activity']['reserved_attempts'],1)
        self.assertEqual(summary['model_activity']['known_reported_tokens'],0)
        self.assertEqual(summary['model_activity']['turns_without_usage'],1)
        self.assertIn('runner_provider_uncertain',[p['kind'] for p in summary['uncertain']])

    def test_saved_success_and_current_file_omission_are_reported_separately(self):
        self.now=1015;self.w.finish_task(self.root,'lead',checks={'fixture':True})
        path=self.state/'files/tasks'/hashlib.sha256(self.root.encode()).hexdigest()/'report [draft] #1.md'
        path.write_text('Unrecorded external change')
        output,summary=self.export()
        self.assertEqual(summary['roots']['succeeded'],1)
        self.assertEqual((summary['files']['copied'],summary['files']['omitted']),(0,1))
        self.assertIn('OMITTED:',(output/'SUMMARY.md').read_text())
        self.assertFalse((output/'files'/self.root/path.name).exists())

    def test_titles_cannot_inject_markdown_sections_or_active_html(self):
        self.w.db.execute('UPDATE tasks SET title=? WHERE id=?',('<script>alert(1)</script>\n# Forged\n[x](https://evil.invalid)',self.root));self.w.db.commit()
        output,_=self.export()
        text=(output/'SUMMARY.md').read_text()
        self.assertNotIn('<script>',text)
        self.assertNotIn('\n# Forged',text)
        self.assertNotIn('[x](https://evil.invalid)',text)

    def test_recorded_deletion_is_separate_from_an_unavailable_result(self):
        receipt=self.files.create_text(self.root,'lead','scratch.txt','Synthetic disposable scratch')
        # Trusted fixture setup only; real approval/release is covered separately.
        self.files.delete_text(self.root,'lead','scratch.txt',expected_sha256=receipt['sha256'])
        output,summary=self.export()
        self.assertEqual((summary['files']['copied'],summary['files']['omitted'],
                          summary['files']['recorded_deletions'],summary['files']['unavailable']),(1,1,1,0))
        self.assertIn('recorded deletion; no payload expected',(output/'SUMMARY.md').read_text())

    def test_summary_write_failure_does_not_return_a_partial_export(self):
        original=Path.write_bytes
        def failing(path,data):
            if path.name=='summary.json':raise OSError('Synthetic metadata write failure')
            return original(path,data)
        with patch.object(Path,'write_bytes',failing),self.assertRaises(OSError):self.export()
        self.assertFalse((self.base/'export').exists())


if __name__=='__main__':unittest.main()
