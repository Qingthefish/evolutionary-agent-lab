"""Presentation entry-point input custody, freshness and zero-call boundaries."""
import json
from pathlib import Path
import socket
import tempfile
import unittest
import io
from contextlib import redirect_stdout, redirect_stderr, closing
from unittest.mock import patch

from scripts import classroom as c
from agent_lab import Workflow
from agent_lab.files import FileTools
from agent_lab.inspection import ArtifactInspector
from agent_lab.core import WorkflowError


class ClassroomTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name)
        self.sock=socket.socket(socket.AF_UNIX)
        self.sock.bind(str(self.base/'docker.sock'))
        self.addCleanup(self.sock.close)
        self.config={'model':'test-no-real-provider','key_env':'CLASSROOM_TEST_KEY',
            'credential_file':'not-used','docker_host':'unix://'+str(self.base/'docker.sock'),
            'python_image':'python@sha256:'+'a'*64}
        self.env=patch.dict('os.environ',{'CLASSROOM_TEST_KEY':'synthetic-test-key'})
        self.env.start();self.addCleanup(self.env.stop)
        self.local=patch.object(c,'LOCAL',self.base/'local');self.local.start();self.addCleanup(self.local.stop)

    def goal(self):
        path=self.base/'teacher.txt';path.write_text('原题\nMake a summary from the supplied data.\n')
        return path

    def test_import_preserves_original_goal_and_inputs_without_execution(self):
        data=self.base/'data.csv';data.write_text('item,value\na,2\nb,3\n')
        directory=c.import_text(self.config,self.goal(),[data]);meta=c.read(directory/'session.json')
        w=Workflow(directory/'state/workflow.sqlite3');files=FileTools(w,directory/'state/files')
        try:
            self.assertEqual(w.task(meta['task'],'operator')['state'],'pending')
            self.assertEqual(w.task(meta['task'],'operator')['title'],self.goal().read_text())
            inspector=ArtifactInspector(w,files)
            self.assertEqual(inspector.read_file(meta['task'],'operator','inputs/01-data.csv')['content'],data.read_text())
            self.assertEqual(inspector.read_file(meta['task'],'operator','inputs/teacher-goal.txt')['content'],self.goal().read_text())
            self.assertEqual(w.db.execute("select count(*) from events where kind='model_attempt_reserved'").fetchone()[0],0)
        finally:files.close();w.close()
        self.assertFalse(meta['web_enabled']);self.assertFalse(meta['memory_enabled'])

    def test_saved_allowance_describes_actual_text_configuration(self):
        from dataclasses import replace
        original=c.live
        def bounded(config):
            live=original(config)
            return replace(live,tree_limits=replace(live.tree_limits,model_attempts=32))
        with patch.object(c,'live',side_effect=bounded):
            directory=c.import_text(self.config,self.goal())
        self.assertEqual(c.read(directory/'session.json')['initial_shared_requests_per_goal'],32)

    def test_direct_goal_preserves_multiline_text_and_does_not_start_the_model(self):
        from agent_lab.hkgai import HKGAIHTTP
        goal='\n请写一份说明。\n\nKeep this table:\n| A | B |\n|---|---|\n| 1 | 2 |\n'
        with patch.object(HKGAIHTTP,'__call__',side_effect=AssertionError('No inference during intake')):
            directory=c.import_goal(self.config,goal)
        meta=c.read(directory/'session.json')
        with closing(Workflow(directory/'state/workflow.sqlite3')) as w:
            self.assertEqual(w.task(meta['task'],'operator')['title'],goal)
            self.assertEqual(w.task(meta['task'],'operator')['state'],'pending')
        output=c.export_text(None,directory)
        self.assertEqual((output/'files'/meta['task']/'inputs/teacher-goal.txt').read_bytes(),goal.encode())

    def test_invalid_direct_goal_is_refused_before_setup_or_new_scene(self):
        for goal in ('', ' \n ', None, '中'*22000):
            with self.subTest(goal_type=type(goal).__name__),patch.object(c,'live',side_effect=AssertionError('No setup for invalid input')):
                with self.assertRaises(ValueError):c.import_goal(self.config,goal)
        self.assertFalse((self.base/'local').exists())

    def test_console_goal_preserves_blank_lines_and_cancels_without_side_effects(self):
        with patch('builtins.input',side_effect=['First line','','第二行','.done']):
            self.assertEqual(c.read_goal(),'First line\n\n第二行')
        with patch('builtins.input',side_effect=['Do not submit','.cancel']):
            self.assertIsNone(c.read_goal())
        with patch('builtins.input',side_effect=EOFError),redirect_stdout(io.StringIO()):
            self.assertIsNone(c.read_goal())
        self.assertFalse((self.base/'local').exists())

    def test_oversized_console_goal_is_drained_through_terminator(self):
        with patch('builtins.input',side_effect=['x'*65537,'q','.done']) as read:
            with self.assertRaises(ValueError):c.read_goal()
        self.assertEqual(read.call_count,3)

    def test_separate_session_root_uses_its_settings_and_preserves_previous_pointer(self):
        self.base.joinpath('local').mkdir()
        pointer=self.base/'local/current.json';pointer.write_text('{"original":"retained"}\n');before=pointer.read_bytes()
        selected=self.base/'trial';selected.mkdir();c.write(selected/'settings.json',self.config)
        previous=c.LOCAL
        with patch('builtins.input',side_effect=['7','Typed goal','','Original second paragraph','.done','','q']),patch.object(c,'open_ui') as opened,redirect_stdout(io.StringIO()):
            c.main(['--session-root',str(selected),'menu'])
        self.assertEqual(c.LOCAL,previous)
        self.assertEqual(pointer.read_bytes(),before)
        current=c.read(selected/'current.json');directory=Path(current['directory'])
        self.assertEqual(directory.parent,selected.resolve())
        opened.assert_called_once_with(self.config,directory)
        meta=c.read(directory/'session.json')
        with closing(Workflow(directory/'state/workflow.sqlite3')) as w:
            task=w.task(meta['task'],'operator')
            self.assertEqual((task['title'],task['state']),('Typed goal\n\nOriginal second paragraph','pending'))

    def test_session_root_is_restored_after_a_command_error(self):
        selected=self.base/'trial-error';selected.mkdir();c.write(selected/'settings.json',self.config)
        previous=c.LOCAL
        with redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):
            c.main(['--session-root',str(selected),'text'])
        self.assertEqual(c.LOCAL,previous)

    def test_new_invocations_use_separate_groups_and_preserve_old_files(self):
        first=c.import_text(self.config,self.goal());before=(first/'session.json').read_bytes()
        second=c.import_text(self.config,self.goal())
        self.assertNotEqual(first,second)
        self.assertNotEqual(c.read(first/'session.json')['chat'],c.read(second/'session.json')['chat'])
        self.assertEqual((first/'session.json').read_bytes(),before)

    def test_existing_run_cannot_be_overwritten(self):
        directory=c.import_text(self.config,self.goal())
        with self.assertRaises(ValueError):c.import_text(self.config,self.goal(),directory=directory)

    def test_utf8_bom_and_crlf_input_bytes_survive_import_and_export(self):
        data=self.base/'windows.csv';raw=b'\xef\xbb\xbfitem,value\r\na,2\r\n';data.write_bytes(raw)
        directory=c.import_text(self.config,self.goal(),[data])
        output=c.export_text(self.config,directory);task=c.read(directory/'session.json')['task']
        self.assertEqual((output/'files'/task/'inputs/01-windows.csv').read_bytes(),raw)

    def test_link_and_non_utf8_inputs_refused_before_task_creation(self):
        goal=self.goal();link=self.base/'link.txt';link.symlink_to(goal)
        with self.assertRaises(OSError):c.import_text(self.config,link)
        binary=self.base/'binary';binary.write_bytes(b'\xff\xfe')
        with self.assertRaises(UnicodeError):c.import_text(self.config,goal,[binary])
        self.assertFalse((self.base/'local/current.json').exists())

    def test_unknown_role_archive_does_not_fall_back_to_default_roles(self):
        from zipfile import ZipFile
        archive=self.base/'different.zip'
        with ZipFile(archive,'w') as z:z.writestr('other.txt','Unknown task format')
        with self.assertRaises(WorkflowError):c.prepare_zip(self.config,archive)
        self.assertFalse((self.base/'local/current.json').exists())

    def test_relocated_role_archive_retains_manifest_roles_and_ordered_goals(self):
        from tests.official_mid_fixture import README_SHA256,write_archive
        from agent_lab.evaluation.official_session import main as session_main
        archive=self.base/'renamed-issued-package.zip';write_archive(archive)
        def local_session(module,args,directory,config,**kwargs):
            self.assertEqual(module,'agent_lab.evaluation.official_session')
            self.assertFalse(kwargs.get('network',False))
            output=io.StringIO()
            with redirect_stdout(output):session_main(list(map(str,args)))
            return json.loads(output.getvalue())
        with patch('agent_lab.evaluation.official_dataset._README_SHA256',README_SHA256),patch.object(c,'call',side_effect=local_session):
            directory=c.prepare_zip(self.config,archive)
            spec=c.read(directory/'session.json')
            self.assertEqual(len(spec['cases']),3)
            for case,item in spec['cases'].items():
                d=Path(item['directory']);plan=c.OfficialMidTestPlan(d/'plan.json')
                scenario=next(s for s in plan.dataset['scenarios'] if s['id']==case)
                w=Workflow(d/'state/workflow.sqlite3')
                try:
                    self.assertEqual({r[0] for r in w.db.execute("select id from actors where kind='agent'")},set(item['role_ids']))
                    self.assertEqual(w.db.execute('select title from tasks').fetchone()[0],scenario['tasks'][0]['prompt'])
                    self.assertEqual(w.db.execute('select count(*) from official_roots').fetchone()[0],1)
                    self.assertEqual(w.db.execute("select count(*) from events where kind='model_attempt_reserved'").fetchone()[0],0)
                finally:w.close()

    def test_export_keeps_pending_state_and_exact_input_contents(self):
        directory=c.import_text(self.config,self.goal());out=c.export_text(self.config,directory)
        result=c.read(out/'results.json')
        task=c.read(directory/'session.json')['task']
        self.assertEqual(result['tasks'][0]['task']['state'],'pending')
        self.assertEqual((out/'files'/task/'inputs/teacher-goal.txt').read_text(),self.goal().read_text())
        w=Workflow(directory/'state/workflow.sqlite3')
        try:self.assertEqual(w.db.execute("select count(*) from events where kind='model_attempt_reserved'").fetchone()[0],0)
        finally:w.close()

    def test_new_course_example_and_discovery_use_the_same_fixed_service(self):
        from agent_lab.hkgai import HKGAIHTTP
        sample=c.settings(c.PROJECT/'config/platform-settings.example.json')
        self.assertEqual(sample['model'],'t2_deepseek-v4-1-flash-1017_fp8_1m')
        self.assertEqual(sample['key_env'],'HKGAI_FINAL_API_KEY')
        with patch('urllib.request.build_opener') as factory:
            client=factory.return_value
            client.open.return_value.__enter__.return_value.status=200
            self.assertTrue(c.api_reachable(self.config)['ok'])
            request=client.open.call_args.args[0]
            self.assertEqual(request.full_url,'https://test-new-api.hkchat.app/v1/models')
            self.assertEqual(request.get_header('User-agent'),HKGAIHTTP.user_agent)
            client.open.assert_called_once()

    def test_old_settings_cannot_forward_previous_course_credentials(self):
        path=self.base/'legacy.json'
        for change in [dict(key_env='COURSE_HKGAI_API_KEY'),dict(credential_file='/old/.env.hkgai')]:
            c.write(path,{**self.config,**change})
            with self.assertRaisesRegex(ValueError,'旧课程接口'):
                c.settings(path)

    def test_zero_call_doctor_does_not_expose_credential(self):
        report=c.doctor(self.config)
        self.assertTrue(report['course_key_available'])
        self.assertNotIn('synthetic-test-key',json.dumps(report))
        self.assertEqual(report['new_model_requests'],0)


if __name__=='__main__':unittest.main()
