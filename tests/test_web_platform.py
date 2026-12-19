"""Real loopback HTTP; synthetic model/fixture responses are not human or capability evidence."""
from contextlib import contextmanager
import base64
import hashlib
import http.client
import json
import io
from contextlib import redirect_stdout
from pathlib import Path
import socket
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from agent_lab.core import WorkflowError
from agent_lab.web.server import LocalServer
from agent_lab.web.service import BrowserService
from agent_lab.tui.controller import ControlCenter
from agent_lab.hkgai import HKGAIHTTP
from agent_lab.deepseek import ProviderError
from agent_lab.web.service import task_attention
from tests.test_role_package import source
from tests.official_mid_fixture import write_archive, README_SHA256


def uploaded(path):
    return {'name':path.name,'base64':base64.b64encode(path.read_bytes()).decode()}


class WebPlatformTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);self.base=Path(temp.name)
        sock=socket.socket(socket.AF_UNIX);sock.bind(str(self.base/'docker.sock'));self.addCleanup(sock.close)
        self.config={'model':'synthetic','key_env':'WEB_TEST_KEY','credential_file':'absent',
            'docker_host':'unix://'+str(self.base/'docker.sock'),'python_image':'python@sha256:'+'a'*64}
        env=patch.dict('os.environ',{'WEB_TEST_KEY':'synthetic-key'});env.start();self.addCleanup(env.stop)
        provider=patch.object(HKGAIHTTP,'__call__',side_effect=AssertionError('No live model in engineering test'))
        provider.start();self.addCleanup(provider.stop)
        self.service=BrowserService(self.base/'web',self.config,attempts=24,seconds=600,operator_note='Synthetic fixture operator')
        self.server=LocalServer(('127.0.0.1',0),self.service)
        thread=threading.Thread(target=self.server.serve_forever,daemon=True);thread.start()
        self.addCleanup(self.server.server_close);self.addCleanup(self.server.shutdown)

    def request(self,method,path,data=None,headers=None):
        connection=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=10)
        h={'X-Agent-Lab':self.server.csrf,'Authorization':'Bearer '+self.server.access}
        if method=='POST':h.update(Origin=self.server.origin,**{'Content-Type':'application/json'})
        h.update(headers or {})
        raw=None if data is None else json.dumps(data).encode()
        connection.request(method,path,raw,h);response=connection.getresponse()
        result=(response.status,dict(response.getheaders()),response.read());connection.close();return result

    def create(self,mode='text',goal='Synthetic ordinary task',files=()):
        status,_,body=self.request('POST','/api/create',{'mode':mode,'goal':goal,'files':[uploaded(p) for p in files]})
        self.assertEqual(status,201,body);return json.loads(body)['id']

    def finish(self,id):
        for _ in range(200):
            job=self.service.jobs.get(id,{})
            if not job.get('running'):return job
            time.sleep(.01)
        self.fail('Business action did not reach a checkpoint')

    def test_http_rejects_csrf_dns_rebinding_and_untrusted_actions(self):
        with self.assertRaises(BlockingIOError):LocalServer(('127.0.0.1',0),self.service)
        self.assertEqual(self.request('GET','/api/sessions',headers={'X-Agent-Lab':'wrong'})[0],403)
        self.assertEqual(self.request('GET','/api/sessions',headers={'Authorization':''})[0],403)
        self.assertEqual(self.request('GET','/',headers={'Host':'attacker.invalid'})[0],403)
        self.assertEqual(self.request('POST','/api/create',{},headers={'Origin':'https://attacker.invalid'})[0],403)
        self.assertEqual(self.request('OPTIONS','/api/create')[0],403)
        status,headers,body=self.request('GET','/')
        self.assertEqual(status,200)
        self.assertNotIn(self.server.access.encode(),body)
        self.assertNotIn(b'__CSRF__',body);self.assertIn("frame-ancestors 'none'",headers['Content-Security-Policy'])
        self.assertEqual(self.request('GET','/../../config/platform-settings.example.json')[0],404)

    def test_actual_http_intake_preserves_multiline_goal_without_inference_or_pointer_change(self):
        goal='Synthetic goal\n\nSecond paragraph <script>alert(1)</script>'
        data=self.base/'data.txt';data.write_text('123\n')
        id=self.create(goal=goal,files=[data]);view=self.service.view(id)
        self.assertEqual(len(view['tasks']),1);task=view['tasks'][0]['task']
        self.assertEqual((task['title'],task['state']),(goal,'pending'))
        self.assertIsNone(view['tasks'][0]['runner'])
        self.assertFalse((self.service.root/'current.json').exists())
        original=self.service.read(id,None,task['id'],'inputs/teacher-goal.txt')
        self.assertEqual(original['content'],goal)
        with self.assertRaises(WorkflowError):self.service.read(id,None,task['id'],'../../settings.json')
        self.assertEqual(self.service.view(id)['tasks'][0]['confirmation'],view['tasks'][0]['confirmation'])
        other=self.create()
        with self.assertRaises(WorkflowError):self.service.read(other,None,task['id'],'inputs/teacher-goal.txt')

    def test_source_role_upload_preserves_team_and_rejects_bad_inputs_before_session(self):
        folder=source(self.base/'package')
        id=self.create(mode='role_files',files=list(folder.iterdir()))
        meta=self.service.scene(id)[0]
        self.assertEqual((meta/'source/02_task.md').read_bytes(),(folder/'02_task.md').read_bytes())
        self.assertEqual({m['id'] for m in self.service.view(id)['conversations'][0]['conversation']['members'] if m['kind']=='agent'},
                         {'lead_editor','numbers_checker','writer','copy_editor'})
        self.assertEqual(self.service.view(id)['tasks'][0]['task']['assignee'],'lead_editor')
        count=len(self.service.sessions())
        status,_,_=self.request('POST','/api/create',{'mode':'role_files','files':[{'name':'../secret','base64':'eA=='}]})
        self.assertEqual(status,400);self.assertEqual(len(self.service.sessions()),count)
        status,_,_=self.request('POST','/api/create',{'mode':'text','goal':'ok','files':[{'name':'x.pdf','base64':'eA=='}]})
        self.assertEqual(status,400)

    def test_classroom_attempt_extension_is_reviewed_once_and_survives_restart(self):
        from tests.test_completion_lifecycle import reply
        self.service.attempts=2
        sid=self.create(mode='role_files',files=list(source(self.base/'roles').iterdir()))
        where=self.service.location(sid)
        root=self.service.view(sid)['tasks'][0]['task']['id']
        advance={'action':'advance','task':root}
        with patch.object(HKGAIHTTP,'__call__',side_effect=[
            reply(('create_text',{'path':'out.md','content':'text'})),reply(('list_files',{})),
            reply(('submit_for_verification',{'summary':'Stored out.md'}))]) as provider:
            self.service._perform(*where,advance)
            offer=self.service.view(sid)['extra_attempts']
            self.assertIsNotNone(offer,self.service.view(sid)['tasks'][0]['runner']['stop_reason'])
            extend={'action':'extend-attempts',**offer,'text':'Please finish the checked file'}
            for bad in ({'confirmation':'stale'},{'after':1234},{'text':' '}):
                with self.assertRaises(WorkflowError):self.service._perform(*where,{**extend,**bad})
            self.service.mutate(sid,extend)
            job=self.finish(sid)
            self.assertNotIn('error',job)
            self.assertEqual(job['result']['budget']['attempts'],2)
            self.assertEqual(provider.call_count,2)
            fresh=BrowserService(self.service.root,self.config)
            with self.assertRaises(WorkflowError):fresh._perform(*where,extend)
            fresh._perform(*where,advance)
            run=fresh.view(sid)['tasks'][0]['runner']
            self.assertEqual((run['attempts'],run['status']),(3,'awaiting_verification'))

    def test_classroom_delivery_decision_reaches_parent_and_blocks_new_work(self):
        from tests.test_completion_lifecycle import reply
        sid=self.create(mode='role_files',files=list(source(self.base/'handoff').iterdir()))
        where=self.service.location(sid)
        root=self.service.view(sid)['tasks'][0]['task']['id']
        advance={'action':'advance','task':root}
        delegate=reply(('delegate_task',{'assignee':'writer','title':'Check only required cases'}))
        submit=reply(('submit_for_verification',{'summary':'Review the recorded evidence'}))
        with patch.object(HKGAIHTTP,'__call__',side_effect=[delegate,submit,delegate,submit]) as model:
            self.service._perform(*where,advance)
            child=next(d for d in self.service.view(sid)['tasks'] if d['task']['parent'])
            self.service._perform(*where,{'action':'review','task':child['task']['id'],'accept':True,
                'confirmation':child['confirmation'],'delivery_only':True,'text':'Hand over with known limitations'})
            BrowserService(self.service.root,self.config)._perform(*where,advance)
            self.assertIn('Hand over with known limitations',str(model.call_args_list[2]))
            view=self.service.view(sid)
            self.assertEqual(len(view['tasks']),2)
            lead=next(d for d in view['tasks'] if d['task']['id']==root)
            self.assertEqual(lead['runner']['status'],'awaiting_verification')
            self.assertEqual(lead['task']['state'],'running')

    def test_classroom_reserve_and_failed_child_are_not_completion(self):
        from tests.test_completion_lifecycle import reply
        self.service.attempts=64
        sid=self.create(mode='role_files',files=list(source(self.base/'protected').iterdir()))
        where=self.service.location(sid)
        root=self.service.view(sid)['tasks'][0]['task']['id']
        advance={'action':'advance','task':root}
        replies=[reply(('delegate_task',{'assignee':'writer','title':'Inspect evidence'}))]
        replies.extend(reply(('create_text',{'path':f'part-{i}.md','content':'draft'})) for i in range(55))
        replies.append(reply(('submit_for_verification',{'summary':'Partial evidence only'})))
        with patch.object(HKGAIHTTP,'__call__',side_effect=replies) as model:
            self.service._perform(*where,advance)
            paused=self.service.view(sid)['paused_tree']
            self.assertEqual(model.call_count,49)
            self.service._perform(*where,{'action':'resume-progress','task':paused['resumable'][0],
                'confirmation':paused['confirmation'],'text':'Collect remaining required evidence'})
            self.service._perform(*where,advance)
            self.assertEqual(model.call_count,56)
            paused=self.service.view(sid)['paused_tree']
            handoff={'action':'end-child','task':paused['handoff'][0],
                     'confirmation':paused['confirmation'],'text':'Stop without further testing'}
            with self.assertRaises(WorkflowError):self.service._perform(*where,{**handoff,'confirmation':'old'})
            self.service._perform(*where,handoff)
            self.assertEqual(model.call_count,56)
            self.service._perform(*where,advance)
            view=self.service.view(sid)
            self.assertEqual(model.call_count,57)
            self.assertEqual(next(d for d in view['tasks'] if d['task']['parent'])['task']['state'],'failed')
            lead=next(d for d in view['tasks'] if d['task']['id']==root)
            self.assertEqual(lead['task']['state'],'running')
            with self.assertRaises(WorkflowError):
                self.service._perform(*where,{'action':'review','task':root,'confirmation':lead['confirmation'],
                    'accept':True,'text':'No waiver provided'})

    def test_exhausted_child_extension_requires_review_before_handoff(self):
        from tests.test_completion_lifecycle import reply
        from agent_lab.export_report import build_summary
        self.service.attempts=2
        sid=self.create(mode='role_files',files=list(source(self.base/'exhausted').iterdir()))
        where=self.service.location(sid)
        root=self.service.view(sid)['tasks'][0]['task']['id']
        with patch.object(HKGAIHTTP,'__call__',side_effect=[
                reply(('delegate_task',{'assignee':'writer','title':'Check file'})),
                reply(('list_files',{}))]) as model:
            self.service._perform(*where,{'action':'advance','task':root})
            view=self.service.view(sid)
            report=build_summary(view['tasks'],[],time.time())
            self.assertEqual(report['tasks'][0]['outcome'],'unfinished at budget boundary')
            self.assertFalse(view['paused_tree'].get('handoff'))
            self.service._perform(*where,{'action':'extend-attempts',**view['extra_attempts'],'text':'Review remaining work'})
            paused=self.service.view(sid)['paused_tree']
            self.assertEqual(len(paused['resumable']),1)
            self.assertEqual(paused['resumable'],paused['handoff'])
            self.service._perform(*where,{'action':'close-unfinished','task':root,
                'confirmation':paused['confirmation'],'text':'Preserve partial evidence'})
            self.assertEqual(self.service.view(sid)['tasks'][0]['task']['state'],'failed')
            self.assertEqual(model.call_count,2)

    def v3_fixture(self):
        from tests.test_completion_lifecycle import reply
        sid=self.create(mode='role_files',files=list(source(self.base/'handoff-files').iterdir()))
        where=self.service.location(sid)
        root=self.service.view(sid)['tasks'][0]['task']['id']
        advance={'action':'advance','task':root}
        with patch.object(HKGAIHTTP,'__call__',side_effect=[
                reply(('delegate_task',{'assignee':'writer','title':'Collect evidence'})),
                reply(('create_text',{'path':'report.md','content':'sample'}),
                      ('create_text',{'path':'private.txt','content':'internal'})),
                reply(('submit_for_verification',{'summary':'Review the recorded checks'}))]):
            self.service._perform(*where,advance)
        child=next(d for d in self.service.view(sid)['tasks'] if d['task']['parent'])
        task=child['task']['id']
        with self.service.center(*where[:2]) as center:
            center.call(lambda b:b.scheduler(root).runner(task)._pause('Synthetic checkpoint','progress_paused'))
        paused=self.service.view(sid)['paused_tree']
        return sid,where,advance,dict(task=task,confirmation=paused['confirmation'],text='Use existing evidence')

    def test_v3_partial_recovery(self):
        from tests.test_completion_lifecycle import reply
        import hashlib,io
        sid,where,advance,decision=self.v3_fixture()
        pick={'path':'report.md','sha256':hashlib.sha256(b'sample').hexdigest()}
        stop=dict(decision,action='end-child')
        for bad in ([pick,pick],[pick,dict(pick,path='private.txt')],[dict(pick,path='../report.md')]):
            with self.assertRaises(WorkflowError):
                self.service._perform(*where,dict(stop,recover=bad))
            self.assertFalse(self.service.view(sid)['tasks'][0]['artifacts'])
        result=self.service._perform(*where,dict(stop,recover=[pick]))
        with self.assertRaises(WorkflowError):self.service._perform(*where,stop)
        fresh=BrowserService(self.service.root,self.config)
        root,child=fresh.view(sid)['tasks']
        self.assertEqual(child['task']['state'],'failed')
        self.assertEqual(len(root['artifacts']),1)
        target=result['recovered'][0]
        with patch.object(HKGAIHTTP,'__call__',side_effect=[
                reply(('accept_artifact',{'artifact_id':target,'allow_failed_source':True})),
                reply(('read_text',{'path':'report.md'})),
                reply(('submit_for_verification',{'summary':'Use the disclosed partial results'}))]) as calls:
            fresh._perform(*where,advance)
            self.assertIn('partial_unreviewed',str(calls.call_args_list[0]))
            self.assertIn('sample',str(calls.call_args_list[-1]))
            self.assertNotIn('private.txt',str(calls.call_args_list[0]))
        record=fresh._perform(*where,{'action':'export'})
        with ZipFile(fresh.root/'downloads'/(record['download']+'.zip')) as archive:
            summary=json.loads(archive.read('summary.json'))
            self.assertEqual(summary['roots']['succeeded'],0)
            self.assertIn(b'partial and unreviewed',archive.read('SUMMARY.md'))
            self.assertEqual(summary['tasks'][1]['recovered_offers'][0]['sha256'],pick['sha256'])
            self.assertTrue(summary['tasks'][1]['operator_stop'])
            self.assertNotIn('files/'+advance['task']+'/private.txt',archive.namelist())

    def test_v3_finalize_and_submit(self):
        from tests.test_completion_lifecycle import reply
        import hashlib
        sid,where,advance,decision=self.v3_fixture()
        self.service._perform(*where,dict(decision,action='resume-progress',finalize_only=True))
        fresh=BrowserService(self.service.root,self.config)
        with patch.object(HKGAIHTTP,'__call__',side_effect=[
                reply(('run_python',{})),
                reply(('delegate_task',{'assignee':'copy_editor','title':'Do more'})),
                reply(('read_text',{'path':'report.md'})),
                reply(('create_text',{'path':'result.md','content':'summary'})),
                reply(('offer_artifact',{'path':'result.md','target_task':advance['task'],
                    'expected_sha256':hashlib.sha256(b'summary').hexdigest()})),
                reply(('submit_for_verification',{'summary':'Submitted result.md for independent review'}))]) as model:
            fresh._perform(*where,advance)
            self.assertEqual(model.call_count,6)
            self.assertIn('Use existing evidence',str(model.call_args_list[-1]))
            self.assertIn('Handoff only',str(model.call_args_list[-1]))
        root,child=fresh.view(sid)['tasks']
        self.assertEqual(len(root['artifacts']),1)
        self.assertEqual(child['runner']['status'],'awaiting_verification')
        self.assertFalse(any(e['kind']=='sandbox_reserved' for e in child['events']))

    def test_v3_finalize_limit(self):
        from tests.test_completion_lifecycle import reply
        sid,where,advance,decision=self.v3_fixture()
        self.service._perform(*where,dict(decision,action='resume-progress',finalize_only=True))
        with patch.object(HKGAIHTTP,'__call__',side_effect=[reply(('create_text',{'path':str(i)+'.md','content':'draft'}))
                                                         for i in range(8)]) as model:
            self.service._perform(*where,advance)
            self.assertEqual(model.call_count,8)
            state=self.service.view(sid)
            self.assertEqual(state['paused_tree']['handoff'],[decision['task']])
            self.assertIn('Handoff allowance',state['tasks'][1]['runner']['stop_reason'])
            self.service._perform(*where,dict(decision,action='end-child',confirmation=state['paused_tree']['confirmation']))
            self.assertFalse(self.service.view(sid)['tasks'][0]['artifacts'])

    def test_v3_review_during_sibling_request(self):
        from tests.test_completion_lifecycle import reply
        sid=self.create(mode='role_files',files=list(source(self.base/'group').iterdir()))
        root=self.service.view(sid)['tasks'][0]['task']['id']
        started=threading.Event()
        release=threading.Event()
        submit=reply(('submit_for_verification',{'summary':'Review the collected evidence'}))
        def wait_for_user(*args,**kwargs):
            started.set()
            if not release.wait(15):raise AssertionError('Review blocked by unrelated request')
            return submit
        responses=iter([reply(*[('delegate_task',{'assignee':a,'title':'Review '+a})
                         for a in ('writer','numbers_checker','copy_editor')]),submit,submit,wait_for_user,
                        reply(('submit_for_verification',{'summary':'Revised evidence ready for review'}))])
        def transport(*args,**kwargs):
            result=next(responses)
            return result() if callable(result) else result
        with patch.object(HKGAIHTTP,'__call__',side_effect=transport) as model:
            self.service.mutate(sid,{'action':'advance','task':root})
            try:
                self.assertTrue(started.wait(5),self.service.jobs[sid])
                view=self.service.view(sid)
                ready=[d for d in view['tasks'] if d['runner']['status']=='awaiting_verification']
                self.assertEqual(len(ready),2)
                for i,d in enumerate(ready):
                    decision={'action':'review','task':d['task']['id'],'confirmation':d['confirmation'],
                              'accept':not i,'text':'Reviewed the available evidence'}
                    self.assertTrue(self.service.mutate(sid,decision)['review_saved'])
                    with self.assertRaises(WorkflowError):self.service.mutate(sid,decision)
                    self.assertTrue(self.service.view(sid)['job']['running'])
                    self.assertEqual(model.call_count,4)
            finally:
                release.set()
            self.assertNotIn('error',self.finish(sid))
            self.assertEqual(model.call_count,5)
            tasks=BrowserService(self.service.root,self.config).view(sid)['tasks']
            self.assertEqual(sum(d['runner']['status']=='awaiting_verification' for d in tasks),2)
            self.assertEqual(tasks[0]['runner']['attempts'],1)

    def test_overnight_import_wait_does_not_exhaust_first_advance(self):
        package=source(self.base/'staged')
        for id in [self.create(),self.create(mode='role_files',files=list(package.iterdir()))]:
            with self.subTest(id=id):
                directory,meta=self.service.scene(id)
                pending=self.service.view(id)['tasks'][0]
                self.assertIsNone(pending['runner'])
                task=pending['task']['id']
                tomorrow=time.time()+86400
                failure=ProviderError('Synthetic HTTP 503',kind='http_status',phase='opening',http_status=503)
                with self.service.center(directory,meta) as center,patch.object(HKGAIHTTP,'__call__',side_effect=failure) as model:
                    center.call(lambda b:setattr(b.workflow,'clock',lambda:tomorrow))
                    center.advance(task)
                    self.assertEqual(model.call_count,1)
                    center.advance(task)
                    self.assertEqual(model.call_count,1)
                after=self.service.view(id)['tasks'][0]
                self.assertEqual(after['runner']['status'],'provider_uncertain')
                self.assertEqual(after['runner']['attempts'],1)
                gaps=[e['detail']['seconds'] for e in after['events'] if e['kind']=='controller_idle']
                self.assertEqual(len(gaps),1)
                self.assertGreater(gaps[0],86000)

    def test_export_download_and_restart_preserve_an_unfinished_task(self):
        id=self.create();self.service.mutate(id,{'action':'export'})
        job=self.finish(id);self.assertNotIn('error',job)
        self.assertIn('pending',job['result']['summary'])
        status,_,raw=self.request('GET','/api/download?export='+job['result']['download'])
        self.assertEqual(status,200)
        direct=self.request('GET','/result/'+job['result']['download'],headers={'Authorization':'','X-Agent-Lab':''})
        self.assertEqual(direct[0],200);self.assertEqual(direct[2],raw)
        import io
        with ZipFile(io.BytesIO(raw)) as archive:
            self.assertIn('SUMMARY.md',archive.namelist());summary=json.loads(archive.read('summary.json'))
            self.assertEqual(summary['roots']['succeeded'],0)
        reopened=BrowserService(self.service.root,self.config)
        self.assertEqual(reopened.view(id)['meta']['attempts'],24)
        self.assertEqual(reopened.view(id)['tasks'][0]['task']['state'],'pending')

    def test_model_change_keeps_old_work_inspectable_and_exportable_without_execution(self):
        old=self.create()
        mid=self.mid_test_archive()
        self.service.config={**self.config,'model':'new-model'}
        for sid,case in ((old,None),(mid,'newsroom')):
            view=self.service.view(sid,case)
            self.assertTrue(view['model_changed'])
            self.assertEqual(view['meta']['model'],'synthetic')
            for action in ('advance','next','review','resend'):
                with self.assertRaisesRegex(WorkflowError,'different model'):
                    self.service._perform(*self.service.location(sid,case),{'action':action})
            self.service.mutate(sid,{'action':'export','case':case})
            self.assertIn('download',self.finish(sid)['result'])
            after=self.service.view(sid,case)
            self.assertEqual([d['confirmation'] for d in view['tasks']],
                             [d['confirmation'] for d in after['tasks']])
            self.assertEqual([d['events'] for d in view['tasks']],[d['events'] for d in after['tasks']])
        fresh=self.service.view(self.create())
        self.assertFalse(fresh['model_changed'])
        self.assertEqual(fresh['meta']['model'],'new-model')

    def mid_test_archive(self):
        archive=self.base/'mid.zip';write_archive(archive)
        def local_session(module,args,directory,config,**kwargs):
            from agent_lab.evaluation.official_session import main
            self.assertEqual(module,'agent_lab.evaluation.official_session')
            output=io.StringIO()
            with redirect_stdout(output):main(list(map(str,args)))
            return json.loads(output.getvalue())
        guard=patch('agent_lab.evaluation.official_dataset._README_SHA256',README_SHA256)
        guard.start();self.addCleanup(guard.stop)
        with patch('scripts.classroom.call',side_effect=local_session):
            return self.create(mode='mid_test',files=[archive])

    def test_mid_stage_budget_512(self):
        self.service.attempts=512
        directory,meta,_=self.service.location(self.mid_test_archive(),'newsroom')
        self.assertEqual(meta['attempts'],512)
        plan=json.loads((directory/'plan.json').read_text())
        self.assertEqual(plan['runtime']['per_scenario_model_attempts'],1024)

    def test_mid_test_zip_keeps_original_order_and_exports_unposted_second_task(self):
        id=self.mid_test_archive()
        v=self.service.view(id,'newsroom')
        self.assertEqual([t['state'] for t in v['ordered']],['pending','not_posted'])
        with self.assertRaises(WorkflowError):self.service._perform(*self.service.location(id,'newsroom'),{'action':'next'})
        self.service.mutate(id,{'action':'export','case':'newsroom'})
        job=self.finish(id);self.assertNotIn('error',job)
        self.assertIn('not_posted',job['result']['summary'])

    def test_web_closes_only_the_exact_paused_tree_then_allows_task_two(self):
        self.service.attempts=2
        self.config.update(delivery_guidance=True,delegation_input_check=True)
        id=self.mid_test_archive()
        where=self.service.location(id,'newsroom')
        statuses=lambda: self.service.view(id,'newsroom')
        self.assertIsNone(statuses()['paused_tree'])
        with self.assertRaises(WorkflowError):
            self.service._perform(*where,{'action':'close-unfinished','task':'bad','text':'Too early'})
        def reply(n):
            call={'id':str(n),'type':'function','function':{'name':'create_text',
                  'arguments':json.dumps({'path':f'note{n}.md','content':'unfinished'})}}
            return json.dumps({'id':'synthetic','model':'synthetic','usage':{
                'prompt_tokens':1,'completion_tokens':2,'total_tokens':3},'choices':[{
                'finish_reason':'tool_calls','message':{'role':'assistant','content':None,'tool_calls':[call]}}]}).encode()
        with patch.object(HKGAIHTTP,'__call__',side_effect=[reply(1),reply(2)]) as provider:
            self.service._perform(*where,{'action':'advance'})
            view=statuses()
            self.assertTrue(view['paused_tree'],view['uncertain'])
            self.assertEqual(len(view['tasks'][0]['files']),2)
            stop={'action':'close-unfinished',**view['paused_tree'],'text':'Preserve these incomplete drafts'}
            with self.assertRaises(WorkflowError):
                self.service._perform(*where, {**stop,'action':'resume-progress'})
            for edit in ({'confirmation':'stale'},{'task':'someone else'},{'text':' '}):
                with self.assertRaises(WorkflowError):self.service._perform(*where,{**stop,**edit})
            self.service._perform(*where,stop)
            self.assertEqual([r['state'] for r in statuses()['ordered']],['failed','not_posted'])
            self.assertIsNone(statuses()['paused_tree'])
            with self.assertRaises(WorkflowError):self.service._perform(*where,stop)
            self.service._perform(*where,{'action':'next'})
            self.assertEqual([r['state'] for r in statuses()['ordered']],['failed','pending'])
            self.assertEqual(provider.call_count,2)

    def test_mid_test_progress_review_saves_guidance_without_spending_or_waiving(self):
        sid=self.mid_test_archive()
        case='newsroom'
        where=self.service.location(sid,case)
        def repeat(n):
            call={'id':str(n),'type':'function','function':{'name':'list_files','arguments':'{}'}}
            return json.dumps({'id':'synthetic','model':'synthetic','usage':{
                'prompt_tokens':1,'completion_tokens':2,'total_tokens':3},'choices':[{
                'finish_reason':'tool_calls','message':{'role':'assistant','content':None,'tool_calls':[call]}}]}).encode()
        with patch.object(HKGAIHTTP,'__call__',side_effect=[repeat(i) for i in range(6)]) as provider:
            self.service._perform(*where,{'action':'advance'})
            view=self.service.view(sid,case)
            paused=view['paused_tree']
            self.assertEqual(paused['resumable'],[view['ordered'][0]['root']])
            action={'id':sid,'case':case,'action':'resume-progress','text':'Use the saved sources to write the report.',
                    'task':paused['task'],'confirmation':paused['confirmation']}
            for bad in ({'confirmation':'old'}, {'task':'wrong'}, {'text':' '}):
                with self.assertRaises(WorkflowError):
                    self.service._perform(*where,{**action,**bad})
            before=provider.call_count
            self.assertEqual(self.request('POST','/api/action',action)[0],202)
            self.assertNotIn('error',self.finish(sid))
            after=self.service.view(sid,case)
            self.assertIsNone(after['paused_tree'])
            self.assertEqual([t['state'] for t in after['ordered']],['running','not_posted'])
            self.assertEqual(after['tasks'][0]['runner']['status'],'ready')
            self.assertEqual(after['tasks'][0]['runner']['attempts'],before)
            with self.assertRaises(WorkflowError):self.service._perform(*where,action)
            self.assertEqual(provider.call_count,before)

    def fixture(self,kind):
        import secrets
        from scripts.classroom import write
        id=secrets.token_hex(16);directory=self.service.root/id
        with closing_center(directory/'state') as center:center.run_scenario(kind)
        write(directory/'web.json',{'mode':'text','title':'Synthetic fixture','attempts':24,'seconds':600,
              'model':self.config['model'],'operator_note':'Synthetic, not real human approval'})
        return id

    def test_exact_approval_is_separate_from_execution_and_stale_or_repeated_release_is_refused(self):
        id=self.fixture('approval');view=self.service.view(id)
        request=next(r for r in view['requests'] if r['status']=='pending')
        args={'request':request['id'],'confirmation':request['confirmation'],'text':'Synthetic fixture decision'}
        self.service.mutate(id,dict(args,action='approve',confirmation='stale'))
        self.assertIn('changed',self.finish(id)['error'])
        self.service.mutate(id,dict(args,action='approve'));self.assertNotIn('error',self.finish(id))
        view=self.service.view(id);req=next(r for r in view['requests'] if r['id']==request['id'])
        self.assertEqual(req['status'],'granted_awaiting_release')
        self.assertEqual(self.service.read(id,None,request['task'],'scratch.txt')['content'],'temporary working notes\n')
        self.service.mutate(id,dict(args,action='release',confirmation=req['confirmation']))
        self.assertNotIn('error',self.finish(id))
        with self.assertRaises(WorkflowError):self.service.read(id,None,request['task'],'scratch.txt')
        self.service.mutate(id,dict(args,action='release',confirmation=req['confirmation']))
        self.assertIn('error',self.finish(id))

    def test_question_response_is_recorded_once_in_the_same_task(self):
        id=self.fixture('delegation');before=self.service.view(id)
        req=next(r for r in before['requests'] if r['kind']=='clarification' and r['status']=='pending')
        self.service.mutate(id,{'action':'answer','request':req['id'],'text':'Synthetic English\nHello'})
        self.assertNotIn('error',self.finish(id))
        after=self.service.view(id);answered=next(r for r in after['requests'] if r['id']==req['id'])
        self.assertEqual(answered['response'],'Synthetic English\nHello')
        self.assertEqual(answered['task'],req['task'])
        self.service.mutate(id,{'action':'answer','request':req['id'],'text':'again'})
        self.assertIn('error',self.finish(id))

    def test_pending_question_blocks_stale_chat_and_checks_the_answer_target(self):
        identifier=self.fixture('delegation')
        where=self.service.location(identifier)
        view=self.service.view(identifier)
        req=next(r for r in view['requests'] if r['status']=='pending')
        with self.assertRaisesRegex(WorkflowError,'decision is waiting'):
            self.service._perform(*where,{'action':'message','chat':req['chat'],'text':'B'})
        answer={'action':'answer','request':req['id'],'text':'B'}
        with self.assertRaisesRegex(WorkflowError,'changed'):
            self.service._perform(*where,dict(answer,confirmation='stale'))
        self.assertEqual(self.service.view(identifier)['conversations'],view['conversations'])
        self.service._perform(*where,dict(answer,confirmation=req['confirmation']))
        after=self.service.view(identifier)
        self.assertEqual(next(r['response'] for r in after['requests'] if r['id']==req['id']),'B')

    def test_mid_test_export_is_scoped_to_its_selected_scenario(self):
        identifier=self.mid_test_archive()
        other=next(c for c in self.service.view(identifier)['cases'] if c!='newsroom')
        self.service.mutate(identifier,{'action':'export','case':'newsroom'})
        self.assertNotIn('error',self.finish(identifier))
        self.assertIn('download',self.service.view(identifier,'newsroom')['job']['result'])
        self.assertEqual(self.service.view(identifier,other)['job'],{})

    def test_read_only_snapshot_available_and_double_click_does_not_queue(self):
        id=self.create();entered=threading.Event();release=threading.Event()
        def slow(*args):entered.set();release.wait(3);return {'synthetic':True}
        with patch.object(self.service,'_perform',side_effect=slow):
            self.service.mutate(id,{'action':'advance'});self.assertTrue(entered.wait(1))
            self.assertTrue(self.service.view(id)['job']['running'])
            with self.assertRaises(WorkflowError):self.service.mutate(id,{'action':'advance'})
            release.set();self.finish(id)

    def test_auth_failure_is_explained_after_export_and_restart_without_reissue(self):
        id=self.create()
        failure=ProviderError('Provider HTTP status 401; no automatic retry',
                              kind='http_status',phase='opening',http_status=401)
        with patch.object(HKGAIHTTP,'__call__',side_effect=failure) as provider:
            self.service.mutate(id,{'action':'advance','task':self.service.view(id)['tasks'][0]['task']['id']})
            self.assertNotIn('error',self.finish(id))
            status,_,raw=self.request('GET','/api/view?id='+id)
            self.assertEqual(status,200);view=json.loads(raw)
            notice=view['attention'][0]
            self.assertEqual((notice['http_status'],notice['attempt'],notice['terminal']),(401,1,True))
            self.assertTrue(notice['usage_unknown'])
            self.assertIn('API key',notice['guidance'])
            self.assertEqual(view['tasks'][0]['task']['state'],'failed')
            self.service.mutate(id,{'action':'export'});job=self.finish(id)
            self.assertNotIn('error',job)
            self.assertIn('turns without usage: 1',job['result']['summary'])
            self.assertEqual(self.service.view(id)['attention'],[notice])
            reopened=BrowserService(self.service.root,self.config)
            self.assertEqual(reopened.view(id)['attention'],[notice])
            self.assertEqual(provider.call_count,1)

    def test_transient_service_failure_remains_explicit_and_resend_is_not_automatic(self):
        id=self.create()
        failure=ProviderError('Provider HTTP status 503; no automatic retry',
                              kind='http_status',phase='opening',http_status=503)
        with patch.object(HKGAIHTTP,'__call__',side_effect=failure) as provider:
            task=self.service.view(id)['tasks'][0]['task']['id']
            self.service.mutate(id,{'action':'advance','task':task});self.finish(id)
            view=self.service.view(id);notice=view['attention'][0]
            self.assertEqual((notice['http_status'],notice['terminal']),(503,False))
            self.assertEqual(view['tasks'][0]['runner']['status'],'provider_uncertain')
            # Viewing an unresolved request or exporting is not permission to resend it.
            self.service.mutate(id,{'action':'export'});self.assertNotIn('error',self.finish(id))
            self.assertEqual(self.service.view(id)['attention'],[notice])
            self.assertEqual(provider.call_count,1)

    def test_course_400_and_invalid_tools_need_an_explicit_operator_decision(self):
        unsafe={'id':'invalid','type':'function','function':{'name':'create_text',
            'arguments':json.dumps({'path':'unexpected.txt','content':'must not run'})}}
        malformed=json.dumps({'id':'bad','model':'synthetic','choices':[{'finish_reason':'invalid',
            'message':{'role':'assistant','content':None,'tool_calls':[unsafe]}}]}).encode()
        for failure,expected in [(ProviderError('HTTP 400',kind='http_status',phase='opening',http_status=400),'400'),
                                 (malformed,'finish reason')]:
            with self.subTest(expected=expected),patch.object(HKGAIHTTP,'__call__',side_effect=[failure]) as provider:
                id=self.create()
                location=self.service.location(id)
                before=self.service.view(id)['tasks'][0]
                task=before['task']['id']
                self.service._perform(*location,{'action':'advance','task':task})
                view=self.service.view(id)
                self.assertIn(expected,view['attention'][0]['title'])
                self.assertEqual(view['tasks'][0]['files'],before['files'])
                self.assertEqual(view['tasks'][0]['runner']['status'],'provider_uncertain')
                self.assertTrue(view['attention'][0]['usage_unknown'])
                self.service._perform(*location,{'action':'export'})
                self.service._perform(*location,{'action':'resend','task':task,'text':'Inspected rejected request'})
                after=self.service.view(id)
                self.assertFalse(after['attention'])
                self.assertEqual(after['tasks'][0]['runner']['attempts'],1)
                self.assertEqual(after['tasks'][0]['runner']['status'],'ready')
                self.assertEqual(provider.call_count,1)

    def test_provider_attention_uses_only_current_bounded_diagnostics(self):
        detail={'task':{'id':'fixture','assignee':'writer','state':'failed'},
                'runner':{'status':'stopped','turns':[{'number':2,'status':'provider_error','usage':None,
                    'error':'untrusted raw error containing private data'}]},
                'events':[{'kind':'provider_request_failed','detail':{'number':1,'diagnostics':{'http_status':401}}},
                          {'kind':'provider_request_failed','detail':{'number':2,'diagnostics':{'http_status':429}}}]}
        notice=task_attention(detail)
        self.assertEqual(notice['http_status'],429)
        self.assertNotIn('untrusted',json.dumps(notice))
        detail['events'][-1]['detail']['diagnostics']['http_status']='401 private data'
        self.assertIsNone(task_attention(detail)['http_status'])
        detail['runner']['turns'].append({'number':3,'status':'calling'})
        self.assertIsNone(task_attention(detail))
        detail['runner']['status']='ready'
        self.assertIsNone(task_attention(detail))


@contextmanager
def closing_center(path):
    center=ControlCenter(path)
    try:yield center
    finally:center.close()
