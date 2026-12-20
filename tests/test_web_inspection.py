"""Real local inspection/export without credentials; all task decisions remain blocked."""
from contextlib import redirect_stdout, redirect_stderr
import errno
import hashlib
import http.client
import io
import json
from pathlib import Path
import tempfile
import threading
import time
import socket
import base64
import unittest
from unittest.mock import patch
from urllib.parse import urlencode
from zipfile import ZipFile

from agent_lab.core import WorkflowError
from agent_lab.hkgai import HKGAIHTTP
from agent_lab.tui.controller import ControlCenter
from agent_lab.web import server as web_server
from agent_lab.web.service import BrowserService


class InspectionTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);self.base=Path(temp.name)
        self.service=BrowserService(self.base/'web')
        self.id='1'*32;self.directory=self.service.root/self.id
        center=ControlCenter(self.directory/'state',human='operator')
        try:
            result=center.run_scenario('delegation')
            center.call(lambda b:b.files.create_text(result['root'],'coordinator','fixture-note.txt','Synthetic saved file for inspection/export only.\n'))
        finally:center.close()
        (self.directory/'web.json').write_text(json.dumps({'mode':'text','title':'Synthetic inspection fixture',
            'attempts':24,'seconds':600,'operator_note':'Synthetic, not a genuine human answer or live model result'}))
        self.server=web_server.LocalServer(('127.0.0.1',0),self.service)
        threading.Thread(target=self.server.serve_forever,daemon=True).start()
        self.addCleanup(self.server.server_close);self.addCleanup(self.server.shutdown)
        self.key=patch('scripts.classroom.credential',side_effect=AssertionError('Inspection cannot read a credential')).start()
        self.provider=patch.object(HKGAIHTTP,'__call__',side_effect=AssertionError('No real model in inspection tests')).start()
        self.addCleanup(patch.stopall)

    def tearDown(self):
        self.assertEqual((self.key.call_count,self.provider.call_count),(0,0))

    def request(self,method,path,data=None):
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=10)
        headers={'X-Agent-Lab':self.server.csrf,'Authorization':'Bearer '+self.server.access}
        if method=='POST':headers.update(Origin=self.server.origin,**{'Content-Type':'application/json'})
        c.request(method,path,None if data is None else json.dumps(data),headers)
        r=c.getresponse();out=(r.status,r.read());c.close();return out

    def state_hash(self):
        return hashlib.sha256((self.directory/'state/workflow.sqlite3').read_bytes()).hexdigest()

    def test_sessions_and_pending_decisions_are_visible_without_settings(self):
        status,raw=self.request('GET','/api/sessions');self.assertEqual(status,200)
        listing=json.loads(raw);self.assertTrue(listing['read_only']);self.assertEqual(listing['sessions'][0]['id'],self.id)
        status,raw=self.request('GET','/api/view?id='+self.id);self.assertEqual(status,200)
        view=json.loads(raw);self.assertTrue(view['read_only'])
        self.assertTrue(any(r['kind']=='clarification' and r['status']=='pending' for r in view['requests']))

    def test_all_http_task_mutations_are_refused_without_changing_the_scene(self):
        before=self.state_hash();children=set(self.service.root.iterdir())
        status,_=self.request('POST','/api/create',{'mode':'text','goal':'Do not create this task','files':[]})
        self.assertEqual(status,400)
        for action in ['advance','answer','approve','deny','release','review','resend','message','chat','task','next']:
            with self.subTest(action=action):
                status,raw=self.request('POST','/api/action',{'id':self.id,'action':action,'text':'not permission'})
                self.assertEqual(status,400);self.assertIn('Read-only',json.loads(raw)['error'])
        self.assertEqual(self.state_hash(),before);self.assertEqual(set(self.service.root.iterdir()),children)
        self.assertEqual(self.service.jobs,{})

    def test_internal_entry_points_also_refuse_execution(self):
        before=self.state_hash()
        for invoke in [self.service.runtime,lambda:self.service.create({}),
                       lambda:self.service._perform(self.directory,{},'operator',{'action':'answer'})]:
            with self.assertRaisesRegex(WorkflowError,'Read-only'):invoke()
        self.assertEqual(self.state_hash(),before)

    def test_file_read_export_download_and_reopening_preserve_pending_state(self):
        before=self.state_hash();view=self.service.view(self.id)
        available=[(d['task']['id'],f['path']) for d in view['tasks'] for f in d['files'] if f['current'] and f['matches_receipt']]
        self.assertTrue(available)
        task,path=available[0]
        status,raw=self.request('GET','/api/file?'+urlencode({'id':self.id,'task':task,'path':path}))
        self.assertEqual(status,200);self.assertIn('content',json.loads(raw))
        status,_=self.request('POST','/api/action',{'id':self.id,'action':'export'});self.assertEqual(status,202)
        for _ in range(300):
            job=self.service.jobs[self.id]
            if not job['running']:break
            time.sleep(.01)
        self.assertFalse(job['running']);self.assertNotIn('error',job)
        status,raw=self.request('GET','/api/download?export='+job['result']['download']);self.assertEqual(status,200)
        with ZipFile(io.BytesIO(raw)) as z:
            self.assertIn('summary.json',z.namelist())
            self.assertIn('synthetic_offline_fixture',z.read('SUMMARY.md').decode().replace('\\_','_'))
        reopened=BrowserService(self.service.root)
        self.assertTrue(reopened.view(self.id)['read_only'])
        self.assertTrue(any(r['status']=='pending' for r in reopened.view(self.id)['requests']))
        self.assertEqual(self.state_hash(),before)

    def test_same_mode_reopen_reuses_the_exact_entry_without_replacing_the_server(self):
        entry=self.server.origin+'/#key='+self.server.access
        access=self.service.root/'.browser-access.json';access.write_text(json.dumps({'url':entry,'read_only':True}))
        before=access.read_bytes()
        with patch('webbrowser.open') as opened:
            web_server.main(['--root',str(self.service.root),'--port',str(self.server.server_port),'--inspect-only','--open-browser'])
            opened.assert_called_once_with(entry)
        self.assertEqual(access.read_bytes(),before)
        self.assertEqual(self.request('GET','/api/sessions')[0],200)

    def test_original_ordered_scene_can_be_inspected_and_exported_without_settings(self):
        from tests.official_mid_fixture import write_archive,README_SHA256
        from agent_lab.evaluation.official_session import main as session_main
        archive=self.base/'original-fixture.zip';write_archive(archive)
        readme=patch('agent_lab.evaluation.official_dataset._README_SHA256',README_SHA256);readme.start();self.addCleanup(readme.stop)
        def prepare(module,args,directory,config,**kwargs):
            self.assertEqual(module,'agent_lab.evaluation.official_session')
            out=io.StringIO()
            with redirect_stdout(out):session_main(list(map(str,args)))
            return json.loads(out.getvalue())
        with socket.socket(socket.AF_UNIX) as sock:
            sock.bind(str(self.base/'docker.sock'))
            config={'model':'synthetic','key_env':'SYNTHETIC_INSPECTION_PREPARATION','credential_file':'absent',
                    'docker_host':'unix://'+str(self.base/'docker.sock'),'python_image':'python@sha256:'+'a'*64}
            preparer=BrowserService(self.service.root,config)
            with patch('scripts.classroom.credential',return_value='synthetic-not-a-course-key'), \
                 patch('scripts.classroom.call',side_effect=prepare), \
                 patch('agent_lab.evaluation.official_dataset._README_SHA256',README_SHA256):
                identifier=preparer.create({'mode':'mid_test','files':[{'name':archive.name,
                    'base64':base64.b64encode(archive.read_bytes()).decode()}]})['id']
        self.assertTrue(self.service.view(identifier)['read_only'])
        view=self.service.view(identifier,'newsroom')
        self.assertEqual([r['state'] for r in view['ordered']],['pending','not_posted'])
        self.service.mutate(identifier,{'action':'export','case':'newsroom'})
        for _ in range(300):
            job=self.service.jobs[identifier]
            if not job['running']:break
            time.sleep(.01)
        self.assertFalse(job['running']);self.assertNotIn('error',job)
        self.assertIn('not_posted',job['result']['summary'])

    def test_reopen_cannot_silently_change_requested_mode(self):
        active_service=BrowserService(self.base/'active',{'synthetic_configuration':'never used for generation'})
        active=web_server.LocalServer(('127.0.0.1',0),active_service)
        try:
            access=active_service.root/'.browser-access.json'
            access.write_text(json.dumps({'url':active.origin+'/#key='+active.access,'read_only':False}))
            before=access.read_bytes()
            with patch('webbrowser.open') as opened,redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as stopped:
                    web_server.main(['--root',str(active_service.root),'--port',str(active.server_port),'--inspect-only','--open-browser'])
                self.assertEqual(stopped.exception.code,1);opened.assert_not_called()
            self.assertEqual(access.read_bytes(),before);self.assertFalse(active_service.read_only)
            self.assertGreaterEqual(active.socket.fileno(),0)
        finally:active.server_close()

    def test_launcher_refuses_stale_or_unlabelled_live_server_after_model_change(self):
        access=self.service.root/'.browser-access.json'
        entry=self.server.origin+'/#key='+self.server.access
        with patch('scripts.classroom.settings',return_value={'model':'new'}),patch('webbrowser.open') as opened:
            for extra in ({},{'model':'old'}):
                access.write_text(json.dumps({'url':entry,'read_only':False,**extra}))
                error=io.StringIO()
                with redirect_stderr(error),self.assertRaises(SystemExit):
                    web_server.main(['--root',str(self.service.root),'--port',str(self.server.server_port),'--open-browser'])
                self.assertIn('different or unknown model',error.getvalue())
                opened.assert_not_called()
            access.write_text(json.dumps({'url':entry,'read_only':False,'model':'new'}))
            web_server.main(['--root',str(self.service.root),'--port',str(self.server.server_port),'--open-browser'])
            opened.assert_called_once_with(entry)

    def test_broken_reopen_record_has_a_clear_error_without_a_traceback(self):
        (self.service.root/'.browser-access.json').write_text('not JSON')
        error=io.StringIO()
        with redirect_stderr(error),patch('webbrowser.open') as opened:
            with self.assertRaises(SystemExit):
                web_server.main(['--root',str(self.service.root),'--port',str(self.server.server_port),'--inspect-only','--open-browser'])
            opened.assert_not_called()
        self.assertIn('Access record unavailable',error.getvalue());self.assertNotIn('Traceback',error.getvalue())


class StartupTests(unittest.TestCase):
    def test_startup_distinguishes_occupied_port_from_permission_denial(self):
        with tempfile.TemporaryDirectory() as tmp:
            for number, explanation in ((errno.EADDRINUSE, 'port is in use'), (errno.EACCES, 'system denied')):
                with self.subTest(errno=number), redirect_stderr(io.StringIO()) as error, \
                        patch.object(web_server, 'LocalServer', side_effect=OSError(number, 'private path')):
                    with self.assertRaises(SystemExit) as stopped:
                        web_server.main(['--root', tmp, '--inspect-only'])
                    self.assertEqual(stopped.exception.code, 1)
                    self.assertIn(explanation, error.getvalue())
                    self.assertNotIn('private path', error.getvalue())

    def test_failed_entry_write_closes_server_before_opening_browser(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stderr(io.StringIO()) as error, \
                patch.object(web_server, 'LocalServer') as build, \
                patch('scripts.classroom.write', side_effect=PermissionError('private path')), \
                patch('webbrowser.open') as opened:
            build.return_value.origin = 'http://127.0.0.1:8766'
            build.return_value.access = 'a' * 64
            with self.assertRaises(SystemExit) as stopped:
                web_server.main(['--root', tmp, '--inspect-only', '--open-browser'])
            self.assertEqual(stopped.exception.code, 1)
            self.assertIn('Cannot save the browser access record', error.getvalue())
            build.return_value.server_close.assert_called_once()
            build.return_value.serve_forever.assert_not_called()
            opened.assert_not_called()

    def run_start(self,root,args):
        server=unittest.mock.MagicMock();server.origin='http://127.0.0.1:8766';server.access='a'*64
        output=io.StringIO()
        with patch.object(web_server,'LocalServer',return_value=server) as build,redirect_stdout(output),patch('webbrowser.open') as opened:
            web_server.main(['--root',str(root),*args])
        self.assertTrue(build.call_args.args[1].read_only);server.server_close.assert_called_once();opened.assert_not_called()
        self.assertTrue(json.loads((root/'.browser-access.json').read_text())['read_only'])
        return output.getvalue()

    def test_missing_settings_start_inspection_without_a_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=self.run_start(Path(tmp)/'web',[])
            self.assertIn('Read-only',out);self.assertNotIn('Traceback',out)

    def test_invalid_settings_do_not_expose_their_content_or_enable_running(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'web';root.mkdir();(root/'settings.json').write_text('{"private":"never-echo-this-value"}')
            out=self.run_start(root,[])
            self.assertIn('Cannot read',out);self.assertNotIn('never-echo-this-value',out)

    def test_explicit_inspection_never_reads_even_an_existing_settings_file(self):
        with tempfile.TemporaryDirectory() as tmp,patch('scripts.classroom.settings',side_effect=AssertionError('Must not load model settings')):
            out=self.run_start(Path(tmp)/'web',['--inspect-only','--settings',str(Path(tmp)/'not-needed.json')])
            self.assertIn('Read-only',out)
