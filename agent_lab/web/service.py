"""One local operator; typed business actions, never a shell or terminal bridge."""
from contextlib import contextmanager, closing
from dataclasses import replace
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import secrets
import sqlite3
import tempfile
import threading
import time
import zipfile

from scripts import classroom as c
from ..core import Workflow, WorkflowError
from ..files import FileTools
from ..inspection import ArtifactInspector
from ..queries import WorkflowQueries, redact
from ..export_snapshot import saved_file_reader, check_journal_mode
from ..tui.controller import ControlCenter
from ..runtime import live_members


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def task_attention(detail):
    """Present only bounded, current provider diagnostics, never raw errors or credentials."""
    runner=detail.get('runner') or {}
    turns=runner.get('turns') or []
    if (runner.get('status') not in {'stopped','provider_uncertain'} or not turns
            or turns[-1].get('status')!='provider_error'):
        return None
    number=turns[-1]['number']
    event=next((e for e in reversed(detail.get('events',[]))
                if e['kind']=='provider_request_failed' and e.get('detail',{}).get('number')==number),{})
    diagnostic=event.get('detail',{}).get('diagnostics',{})
    status=diagnostic.get('http_status')
    if type(status) is not int or not 100<=status<=599:status=None
    if status==400 and runner.get('status')=='provider_uncertain':
        title='The course API declined this request'
        guidance='No tools ran on this turn. Export and inspect the record before allowing a new attempt. Contact the course team if this repeats.'
    elif diagnostic.get('kind')=='invalid_completion' and runner.get('status')=='provider_uncertain':
        title='Invalid model finish reason'
        guidance='Tool calls from this response were discarded. Check the record before allowing a new attempt.'
    elif status in {401,403}:
        title='Model access denied'
        guidance='Check the local course API key and access permissions. Never paste a key into a task or conversation.'
    elif status==429:
        title='Request limited by the provider'
        guidance='Check request limits, concurrency and account status. This response alone does not indicate the remaining balance.'
    elif status and status>=500:
        title='Model service interrupted'
        guidance='Check service availability and the prior request before allowing a new attempt.'
    else:
        title='Model request incomplete'
        guidance='Check the provider diagnostics in Activity before deciding how to proceed.'
    if status:title+=f' (HTTP {status})'
    return {'task':detail['task']['id'],'assignee':detail['task']['assignee'],
            'title':title,'guidance':guidance,'http_status':status,'attempt':number,
            'usage_unknown':turns[-1].get('usage') is None,
            'terminal':detail['task']['state'] in c.TERMINAL}


def budget_remaining(w,root):
    row=w.db.execute('SELECT limits,attempts FROM tree_budgets WHERE root=?',(root,)).fetchone()
    return json.loads(row['limits'])['model_attempts']>row['attempts']


def paused_tree(view, classroom=False):
    """Bind a stop or resume to an idle tree and the displayed file receipts."""
    active = next((r for r in view.get('ordered', []) if r['state'] not in c.TERMINAL
                   and r['state'] != 'not_posted'), None)
    if classroom:
        roots=[d['task']['id'] for d in view['tasks'] if not d['task']['parent'] and d['task']['state'] not in c.TERMINAL]
        active={'root':roots[0]} if len(roots)==1 and not view['attention'] else None
    if not active or view.get('uncertain'):
        return None
    tasks = {d['task']['id']: d for d in view['tasks']}
    tree = {active['root']}
    for _ in range(len(tasks)):
        children = {t for t,d in tasks.items() if d['task']['parent'] in tree}
        if children <= tree:
            break
        tree.update(children)
    states = {(tasks[t].get('runner') or {}).get('status') for t in tree}
    if not states & {'progress_paused','budget_paused'} or states & {'calling','processing','provider_uncertain'}:
        return None
    paused={'task':active['root'],'confirmation':fingerprint({t:tasks[t]['confirmation'] for t in tree})}
    if view.get('remaining',{}).get(active['root']):
        paused['handoff']=[t for t in tree if tasks[t]['task']['parent']==active['root']
            and (tasks[t].get('runner') or {}).get('status') in ('progress_paused','budget_paused')
            and tasks[t]['task']['state']=='running' and not any(
                other not in (active['root'],t) and tasks[other]['task']['state'] not in c.TERMINAL for other in tree)]
    if 'budget_paused' not in states:
        paused['resumable'] = sorted(t for t in tree if tasks[t]['task']['state'] not in c.TERMINAL
                                     and (tasks[t].get('runner') or {}).get('status') == 'progress_paused')
    return paused


def extra_attempts(view, initial):
    """One explicit extension for the first paused classroom tree. Never a provider retry."""
    if view['uncertain'] or view['attention']:
        return None
    tasks={d['task']['id']:d for d in view['tasks']}
    for d in tasks.values():
        runner=d.get('runner') or {}
        if (d['task']['state'] in c.TERMINAL or runner.get('status')!='budget_paused'
                or 'attempt' not in (runner.get('stop_reason') or '').lower()):
            continue
        root=d['task']
        while root['parent']:
            root=tasks[root['parent']]['task']
        rid=root['id']
        if root['state'] in c.TERMINAL or any(e['kind']=='execution_limits_extended' for e in tasks[rid]['events']):
            continue
        if initial>=2048 or view.get('remaining',{}).get(rid):continue
        return {'task':rid,'before':initial,'after':min(initial+32,2048),
                'confirmation':fingerprint([initial,[t['confirmation'] for t in view['tasks']]])}
    return None


def snapshot(state, human):
    """Consistent read-only snapshot; stays available while a model job is running."""
    check_journal_mode(state/'workflow.sqlite3')
    with closing(sqlite3.connect((state/'workflow.sqlite3').as_uri()+'?mode=ro', uri=True)) as source, \
            closing(sqlite3.connect(':memory:', isolation_level=None)) as db:
        source.backup(db); db.row_factory=sqlite3.Row
        w=object.__new__(Workflow);w.db=db;w.clock=time.time
        q=WorkflowQueries(w)
        with saved_file_reader(w,state) as files:
            inspector=ArtifactInspector(w,files)
            details=[]
            for task in q.tasks(human):
                detail=q.task_detail(task['id'],human)
                detail['files']=inspector.list_files(task['id'],human)
                detail['confirmation']=fingerprint({'task':detail['task']['id'],
                    'state':detail['task']['state'],'revision':detail['task'].get('revision'),
                    'runner':{k:detail['runner'].get(k) for k in ('status','attempts')} if detail['runner'] else None,
                    'files':detail['files']})
                details.append(detail)
            requests=q.requests(human)
            for request in requests:
                request['confirmation']=fingerprint({k:request.get(k) for k in
                    ('id','task','kind','action','digest','status','answered','approved','consumed','revision','task_revision')})
            remaining={r['root']:budget_remaining(w,r['root']) for r in db.execute('SELECT root FROM tree_budgets')} if db.execute(
                "SELECT 1 FROM sqlite_master WHERE name='tree_budgets'").fetchone() else {}
            return {'tasks':details,'requests':requests,'metrics':q.metrics(human),'remaining':remaining,
                    'attention':[notice for d in details if (notice:=task_attention(d)) is not None],
                    'uncertain':q.uncertain(human),
                    'conversations':[{'conversation':chat,'feed':q.conversation_feed(chat['id'],human)}
                                     for chat in q.conversations(human)]}


def waivers(data):
    """Failed-subtask waivers the reviewer explicitly confirmed in the browser (2026-12-10); empty by default."""
    from ..completion import waiver_list
    return list(waiver_list(data.get('waive_failed_subtasks',[])))


class BrowserService:
    def __init__(self, root, config=None, *, attempts=256, seconds=14400, operator_note=''):
        self.root=Path(root).resolve();self.root.mkdir(parents=True,mode=0o700,exist_ok=True)
        if type(attempts) is not int or not 1<=attempts<=2048:raise ValueError('Invalid request allowance')
        if type(seconds) is not int or not 60<=seconds<=14400:raise ValueError('Invalid time allowance')
        self.config=config;self.read_only=config is None
        self.attempts=attempts;self.seconds=seconds;self.operator_note=operator_note
        self.jobs={};self.lock=threading.RLock()
        self.reviewing=set()

    def runtime(self):
        self.require_execution()
        try:
            live=c.live(self.config)
        except ValueError as exc:
            if str(exc).startswith('课程凭证'):
                raise WorkflowError('Course credentials unavailable. Check the local configuration. No model request was sent.') from None
            raise
        return replace(live, role_limits=replace(live.role_limits,model_attempts=self.attempts,duration_seconds=self.seconds),
                       tree_limits=replace(live.tree_limits,model_attempts=self.attempts,duration_seconds=self.seconds))

    def require_execution(self):
        if self.read_only:raise WorkflowError('Read-only mode. Configure the course model and reopen the launcher.')

    def model_changed(self, meta):
        return not self.read_only and meta.get('model') != self.config.get('model')

    def scene(self, identifier):
        if not isinstance(identifier,str) or not re.fullmatch('[a-f0-9]{32}',identifier):
            raise WorkflowError('Unknown session')
        directory=self.root/identifier
        if directory.is_symlink() or not (directory/'web.json').is_file():raise WorkflowError('Unknown session')
        meta=json.loads(c.text_input(directory/'web.json',limit=65536))
        # Absolute source paths come only from trusted setup, never from an HTTP request.
        return directory,meta

    def sessions(self):
        values=[]
        for directory in sorted(self.root.iterdir(),reverse=True):
            if re.fullmatch('[a-f0-9]{32}',directory.name) and not directory.is_symlink():
                try:
                    _,meta=self.scene(directory.name)
                    values.append({'id':directory.name,**meta})
                except (OSError,ValueError,WorkflowError):continue
        return values

    def create(self, data):
        self.require_execution()
        mode=data.get('mode','text');goal=data.get('goal','');uploads=data.get('files',[])
        if mode not in {'text','role_files','mid_test'} or not isinstance(uploads,list) or len(uploads)>16:
            raise WorkflowError('Choose a supported task format and at most 16 files')
        identifier=secrets.token_hex(16);directory=self.root/identifier
        with tempfile.TemporaryDirectory(prefix='.upload-',dir=self.root) as tmp:
            paths=[];names=set()
            for item in uploads:
                name=item.get('name') if isinstance(item,dict) else None
                if (not isinstance(name,str) or not name or len(name)>180 or name in names
                        or name in {'.','..'} or any(ch in name for ch in '/\\:\x00')
                        or any(ord(ch)<32 for ch in name)):
                    raise WorkflowError('Unsafe or duplicate upload filename')
                names.add(name)
                try:raw=base64.b64decode(item['base64'],validate=True)
                except (ValueError,KeyError,TypeError):raise WorkflowError('Invalid uploaded bytes') from None
                if len(raw)>1048576:raise WorkflowError('Each upload must be at most 1 MiB')
                path=Path(tmp)/name;path.write_bytes(raw);path.chmod(0o600);paths.append(path)
            runtime=self.runtime()
            if mode=='text':
                if any(p.suffix.lower() not in {'.md','.txt'} for p in paths):
                    raise WorkflowError('Ordinary attachments must be UTF-8 MD/TXT')
                if isinstance(goal,str) and not goal.strip() and paths:
                    if paths[0].stat().st_size>65536:
                        raise WorkflowError('The first file used as a goal must be at most 64 KiB')
                    goal=c.text_input(paths.pop(0),limit=65536)
                if not isinstance(goal,str) or not goal.strip() or len(goal.encode())>65536:
                    raise WorkflowError('Provide a nonempty goal of at most 64 KiB')
                c.import_goal(self.config,goal,paths,directory=directory,runtime=runtime,remember_session=False)
                title=goal[:80]
            elif mode=='role_files':
                if len(paths)==1 and paths[0].suffix.lower()=='.zip':source=paths[0]
                elif names=={'README.md','01_role_initialization.md','02_task.md'}:source=Path(tmp)
                else:raise WorkflowError('Select the three original role files together, or their ZIP')
                c.import_roles(self.config,source,directory=directory,runtime=runtime,remember_session=False)
                title=c.read(directory/'role-manifest.json')['task'][:80]
            else:
                if len(paths)!=1 or paths[0].suffix.lower()!='.zip':raise WorkflowError('Select the original mid-test ZIP')
                c.prepare_zip(self.config,paths[0],directory=directory,remember_session=False,
                              per_scenario_attempts=self.attempts*2)
                for name in c.read(directory/'session.json')['cases']:
                    w=Workflow(directory/name/'state/workflow.sqlite3')
                    try:FileTools(w,directory/name/'state/files').close()
                    finally:w.close()
                title='Mid-test'
        c.write(directory/'web.json',{'title':title,'mode':mode,'created':time.time(),
                'attempts':self.attempts,'seconds':self.seconds,'operator_note':self.operator_note,
                'model':runtime.model,'generation_on_import':0})
        return {'id':identifier}

    def location(self, identifier, case=None):
        directory,meta=self.scene(identifier)
        if meta['mode']=='mid_test':
            cases=c.read(directory/'session.json')['cases']
            if case not in cases:raise WorkflowError('Select an original scenario')
            directory=directory/case
            return directory,meta,'requester'
        if case:raise WorkflowError('This session has no scenario selector')
        return directory,meta,'operator'

    def view(self, identifier, case=None):
        directory,meta=self.scene(identifier)
        cases=list(c.read(directory/'session.json')['cases']) if meta['mode']=='mid_test' else []
        if cases and case is None:return {'id':identifier,'meta':meta,'cases':cases,'tasks':[],'requests':[],'conversations':[],
                                         'read_only':self.read_only}
        location,_,human=self.location(identifier,case)
        # Capture job state first. A completed job must never accompany a snapshot
        # taken before its decision. A busy snapshot refreshes on the next poll.
        with self.lock:job=dict(self.jobs.get(identifier,{}))
        if job.get('case')!=case:
            job={'running':True,'action':'other'} if job.get('running') else {}
        value=snapshot(location/'state',human)
        if meta['mode']=='role_files':
            value['extra_attempts']=extra_attempts(value,meta['attempts'])
        if meta['mode'] in ('role_files','text'):
            value['paused_tree']=paused_tree(value,True)
            if meta['mode']=='text' and value['paused_tree']:
                value['paused_tree'].pop('handoff',None)
        if cases:
            with self.canonical(location,False) as (session,_,_):value['ordered']=session.status()['tasks']
            value['paused_tree']=paused_tree(value)
            value['extra_attempts']=extra_attempts(value,meta['attempts'])
        return {'id':identifier,'meta':meta,'cases':cases,'job':job,'read_only':self.read_only,
                'model_changed':self.model_changed(meta),**value}

    @contextmanager
    def center(self, directory, meta, task=None):
        live=self.runtime()
        attempts=meta['attempts']
        if meta['mode']=='role_files':
            if task:
                # Only this root and its children inherit an approved increase.
                with closing(sqlite3.connect((directory/'state/workflow.sqlite3').as_uri()+'?mode=ro',uri=True)) as db:
                    row=db.execute("""WITH RECURSIVE chain(id,parent) AS (
                        SELECT id,parent FROM tasks WHERE id=? UNION
                        SELECT t.id,t.parent FROM tasks t JOIN chain c ON t.id=c.parent)
                        SELECT detail FROM events WHERE kind='execution_limits_extended'
                        AND task IN (SELECT id FROM chain WHERE parent IS NULL)
                        ORDER BY sequence DESC LIMIT 1""",(task,)).fetchone()
                    if row:
                        attempts=json.loads(row[0])['new_limits']['model_attempts']
            roles=c.read(directory/'role-manifest.json')['roles']
            live=replace(live,role_prompts=tuple((r['id'],r['prompt']) for r in roles),enable_web=False,enable_memory=False)
        # Reopening must retain the original operating allowance.
        live=replace(live,role_limits=replace(live.role_limits,model_attempts=attempts,duration_seconds=meta['seconds']),
                     tree_limits=replace(live.tree_limits,model_attempts=attempts,duration_seconds=meta['seconds']))
        center=ControlCenter(directory/'state',human='operator',live=live)
        try:yield center
        finally:center.close()

    @contextmanager
    def canonical(self, directory, execute):
        from ..evaluation.official import OfficialMidTestPlan
        from ..evaluation.official_session import OfficialScenarioSession
        from ..evaluation.official_live import runtime_config,runtime_services,make_scheduler
        plan=OfficialMidTestPlan(directory/'plan.json');w=Workflow(directory/'state/workflow.sqlite3')
        files=FileTools(w,directory/'state/files');services=None
        try:
            session=OfficialScenarioSession.open(w,plan);status=session.status()
            active=next((t for t in status['tasks'] if t['state'] not in c.TERMINAL and t['state']!='not_posted'),None)
            scheduler=None
            if active and execute:
                python=session.scenario['id']!='newsroom'
                live=runtime_config(session,plan,active['sequence'],allow_network=True,
                    environ={self.config['key_env']:c.credential(self.config)},output_token_ceiling=8192,
                    execution_profile='quality',socket_timeout=180,stream_responses=True,
                    docker_host=self.config['docker_host'] if python else None,
                    image=self.config['python_image'] if python else None)
                # A delivery grant applies only to its own root, never to the other stage.
                grant=w.db.execute("SELECT detail FROM events WHERE task=? AND kind='execution_limits_extended' "
                                   "AND json_extract(detail,'$.delivery_recovery')=1",(active['root'],)).fetchone()
                if grant:
                    limit=json.loads(grant[0])['new_limits']['model_attempts']
                    live=replace(live,role_limits=replace(live.role_limits,model_attempts=limit),
                                 tree_limits=replace(live.tree_limits,model_attempts=limit))
                services=runtime_services(w,files,live)
                scheduler=make_scheduler(session,active['root'],files,live,services,show_execution_budget=True,
                    delivery_guidance=self.config.get('delivery_guidance',False),
                    delegation_input_check=self.config.get('delegation_input_check',False))
            yield session,files,scheduler
        finally:
            if services:services.close()
            files.close();w.close()

    def read(self, identifier, case, task, path):
        directory,_,human=self.location(identifier,case)
        # Use the inspector, never an HTTP-supplied host path.
        with closing(sqlite3.connect((directory/'state/workflow.sqlite3').as_uri()+'?mode=ro',uri=True)) as db:
            db.row_factory=sqlite3.Row;w=object.__new__(Workflow);w.db=db;w.clock=time.time
            with saved_file_reader(w,directory/'state') as files:
                return ArtifactInspector(w,files).read_file(task,human,path)

    def mutate(self, identifier, data):
        if data.get('action')!='export':self.require_execution()
        directory,meta,human=self.location(identifier,data.get('case'))
        action=data.get('action');task=data.get('task');request=data.get('request')
        if action not in {'advance','review','answer','approve','deny','release','resend','message','chat','task','next','export','close-unfinished','resume-progress','extend-attempts','end-child'}:
            raise WorkflowError('Unknown business action')
        with self.lock:
            if identifier in self.reviewing:
                raise WorkflowError('A review is being saved. Refresh before trying again.')
            job=self.jobs.get(identifier,{})
            during_run=job.get('running',False)
            if during_run:
                if (action!='review' or job['action']!='advance' or meta['mode'] not in ('role_files','text')
                        or data.get('case')!=job.get('case') or data.get('delivery_only')):
                    raise WorkflowError('This session is still running; wait for its checkpoint')
                self.reviewing.add(identifier)
            else:
                self.jobs[identifier]={'running':True,'action':action,'task':task,'case':data.get('case'),'started':time.time()}
        if during_run:
            # Only settle an existing independent proposal. No second scheduler step, claim or provider call.
            try:
                view=snapshot(directory/'state',human)
                tasks={d['task']['id']:d for d in view['tasks']}
                candidate=tasks.get(task)
                if (not candidate or not candidate['task']['parent'] or candidate['task']['state']!='running'
                        or (candidate.get('runner') or {}).get('status')!='awaiting_verification'):
                    raise WorkflowError('Only a pending child proposal can be reviewed during execution')
                root=task
                while tasks[root]['task']['parent']:
                    root=tasks[root]['task']['parent']
                if root!=job['task']:
                    raise WorkflowError('Review must belong to the active tree')
                self._perform(directory,meta,human,data)
                return {'review_saved':True}
            finally:
                with self.lock:self.reviewing.discard(identifier)
        def perform():
            try:
                result=self._perform(directory,meta,human,data)
                with self.lock:self.jobs[identifier].update(running=False,result=result,ended=time.time())
            except Exception as error:
                with self.lock:self.jobs[identifier].update(running=False,error=str(redact(str(error))),ended=time.time())
        threading.Thread(target=perform,daemon=True,name='browser-business-action').start()
        return {'queued':True}

    def _perform(self, directory, meta, human, data):
        if data.get('action')!='export':
            self.require_execution()
            if self.model_changed(meta):
                raise WorkflowError('This session uses a different model. Export it or start a new session.')
        action=data['action'];task=data.get('task');request=data.get('request')
        text=data.get('text','')
        if not isinstance(text,str) or len(text)>4096:raise WorkflowError('Responses must be at most 4096 characters')
        if action=='message':
            # Another tab may have advanced the team since the composer opened.
            if any(r['task_state'] not in c.TERMINAL and r['status'] in {'pending','granted_awaiting_release'}
                   for r in snapshot(directory/'state',human)['requests']):
                raise WorkflowError('A decision is waiting. Refresh and use the task response form.')
        if action in {'approve','deny','release','review'} or (
                action in {'answer','resend','advance'} and 'confirmation' in data):
            view=snapshot(directory/'state',human)
            if action in {'review','resend','advance'}:
                row=next((d for d in view['tasks'] if d['task']['id']==task),None)
            else:
                row=next((r for r in view['requests'] if r['id']==request),None)
            if row is None or data.get('confirmation')!=row['confirmation']:
                raise WorkflowError('The displayed submission or exact action changed; refresh and inspect it again')
        if action in {'close-unfinished','resume-progress','end-child'}:
            if meta['mode'] not in ('mid_test','role_files','text') or not text.strip():
                raise WorkflowError('A paused goal and a written decision are required')
            current=snapshot(directory/'state',human)
            if meta['mode']=='mid_test':
                with self.canonical(directory,False) as (session,_,_):
                    current['ordered']=session.status()['tasks']
            paused=paused_tree(current,meta['mode']!='mid_test')
            if not paused or paused['confirmation']!=data.get('confirmation'):
                raise WorkflowError('No matching paused task tree. Refresh and inspect the current files.')
            if action=='resume-progress' and task not in paused.get('resumable',[]):
                raise WorkflowError('Only a task paused for progress review can receive guidance')
            if action=='close-unfinished' and task!=paused['task']:
                raise WorkflowError('Only the paused root can be closed')
            if action=='end-child' and (meta['mode'] not in ('role_files','mid_test') or task not in paused.get('handoff',[])):
                raise WorkflowError('Only a paused classroom child can be handed back')
        if action=='export':
            target=directory/('web-export-'+c.stamp())
            if meta['mode']=='mid_test':
                from ..evaluation.official_export import export
                export(directory/'plan.json',directory/'state',target)
            else:
                from ..tui.export import export_session
                export_session(directory/'state',target,human=human)
            # Download exposes only this newly generated immutable archive, never arbitrary paths.
            export_id=secrets.token_hex(16);downloads=self.root/'downloads';downloads.mkdir(mode=0o700,exist_ok=True)
            archive=downloads/(export_id+'.zip')
            with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
                for p in sorted(target.rglob('*')):
                    if p.is_file() and not p.is_symlink():z.write(p,p.relative_to(target).as_posix())
            archive.chmod(0o600)
            return {'download':export_id,'summary':(target/'SUMMARY.md').read_text()}
        if meta['mode']=='mid_test' and action not in {'extend-attempts','end-child','resume-progress'}:
            from ..evaluation.official_live import run_to_boundary, review_proposal, reconcile
            with self.canonical(directory,True) as (session,files,scheduler):
                if action=='next':
                    rows=session.status()['tasks']
                    if rows[0]['state'] not in c.TERMINAL or rows[1]['state']!='not_posted':raise WorkflowError('The first task must finish before posting the second')
                    result=session.post(2,session.agents[0])
                    if rows[0]['state']=='succeeded':
                        inspector=ArtifactInspector(session.workflow,files)
                        for f in inspector.list_files(rows[0]['root'],human):
                            if f['current'] and f['matches_receipt'] and not f['error']:
                                session.carry(files,source_task=rows[0]['root'],source_path=f['path'],
                                              sha256=f['current']['sha256'],target_path=f['path'])
                    return result
                if scheduler is None:raise WorkflowError('No active original task')
                if task and task not in {r['id'] for r in WorkflowQueries(session.workflow).tasks(human)}:
                    raise WorkflowError('Unknown task')
                if action=='advance':return run_to_boundary(scheduler)
                if action=='review':return review_proposal(scheduler,task,'accept' if data.get('accept') is True else 'reject',text,
                                                           waive_failed_subtasks=waivers(data),delivery_only=data.get('delivery_only') is True)
                if action=='answer':return session.workflow.respond(request,human,answer=text)
                if action in {'approve','deny'}:return session.workflow.respond(request,human,approve=action=='approve')
                if action=='release':
                    row=session.workflow.request(request,human)
                    return scheduler.runner(row['task']).gateway.release_approved(request)
                if action in {'resend','close-unfinished','resume-progress'}:return reconcile(scheduler,task,action,text,human=human)
                if action=='message':return session.workflow.post_message(data['chat'],human,text)
                raise WorkflowError('Original scenario roles and task order cannot be replaced')
        if action=='extend-attempts':
            from ..execution_control import configuration_sha256, extend_execution
            from .. import budget
            if meta['mode'] not in ('role_files','mid_test') or not text.strip():
                raise WorkflowError('Provide a delivery recovery reason')
            offer=extra_attempts(snapshot(directory/'state',human),meta['attempts'])
            if not offer or any(data.get(k)!=v for k,v in offer.items()):
                raise WorkflowError('The paused task or limit changed. Check the saved work again.')
            def extend(scheduler,limits):
                if not scheduler or scheduler.root!=task:
                    raise WorkflowError('Only the active root can receive a delivery grant')
                w=scheduler.workflow
                usage=budget.status(w,task)
                if (usage['limits']['model_attempts']!=offer['before'] or
                        usage['attempts']!=offer['before']):
                    raise WorkflowError('The attempt limit does not match this pause')
                limit=offer['after']
                return extend_execution(w,task,human,expected_sha256=configuration_sha256(w,task),
                    tree_limits=replace(limits,model_attempts=limit),
                    roles={k:replace(r,limits=replace(r.limits,model_attempts=limit)) for k,r in scheduler.roles.items()},
                    reason=text,review_children=True,delivery_recovery=True)
            if meta['mode']=='mid_test':
                with self.canonical(directory,True) as (_,_,scheduler):
                    if not scheduler:raise WorkflowError('No active stage')
                    return extend(scheduler,budget.TreeLimits(**budget.status(scheduler.workflow,task)['limits']))
            with self.center(directory,meta,task) as center:
                return center.call(lambda b:extend(b.scheduler(task),b.live.tree_limits))
        if action in {'close-unfinished','resume-progress','end-child'}:
            from ..evaluation.official_live import reconcile
            def resolve(scheduler,files):
                if not scheduler or scheduler.root!=paused['task']:
                    raise WorkflowError('No matching active task tree')
                if action=='resume-progress' and data.get('finalize_only') is True:
                    if meta['mode'] not in ('mid_test','role_files') or not scheduler.workflow.task(task,human)['parent']:
                        raise WorkflowError('Select a paused classroom child')
                    if scheduler.workflow.db.execute('SELECT owner FROM scheduler_runs WHERE root=?',(paused['task'],)).fetchone()[0]:
                        raise WorkflowError('Wait for the active controller')
                    return scheduler.runner(task).resume_progress(text,finalize_only=True)
                if action!='end-child':
                    return reconcile(scheduler,task,action,text,human=human)
                w=scheduler.workflow
                runner=scheduler.runner(task)
                if (not scheduler.child_retries or runner.status()['runner_state'] not in ('progress_paused','budget_paused')
                        or w.db.execute('SELECT owner FROM scheduler_runs WHERE root=?',(paused['task'],)).fetchone()[0]
                        or not budget_remaining(w,paused['task'])):
                    raise WorkflowError('No parent allowance available. Review the limit or export unfinished work.')
                recovered=files.stop_with_recovery(task,human,text,data.get('recover',[]))
                return {'child':'failed','model_requests':0,'parent_accepted':False,'recovered':recovered}
            if meta['mode']=='mid_test':
                with self.canonical(directory,True) as (_,files,scheduler):return resolve(scheduler,files)
            with self.center(directory,meta,task) as center:
                return center.call(lambda b:resolve(b.scheduler(paused['task']),b.files))
        with self.center(directory,meta,task) as center:
            if action=='advance':return center.advance(task)
            if action=='review':return center.review(task,accept=data.get('accept') is True,feedback=text,
                                                     delivery_only=meta['mode']=='role_files' and data.get('delivery_only') is True,
                                                     waive_failed_subtasks=waivers(data),how='use Waive listed failures and accept')
            if action=='answer':return center.answer(request,text)
            if action in {'approve','deny'}:return center.decide(request,action=='approve')
            if action=='release':return center.release(request)
            if action=='resend':return center.resend(task,text)
            if action=='message':return center.post_message(data['chat'],text)
            if action=='chat':
                people=data.get('participants')
                allowed=set(live_members(center.live))
                if not isinstance(people,list) or not people or not set(people)<=allowed:raise WorkflowError('Choose configured agents')
                return {'chat':center.create_conversation(data['kind'],people)}
            if action=='task':
                goal=data.get('goal')
                if not isinstance(goal,str) or not goal.strip() or len(goal.encode())>65536:raise WorkflowError('Provide a task within 64 KiB')
                result=center.create_task(data['chat'],data['assignee'],goal)
                center.call(lambda b:b.files.provide_text(result['task'],b.human,'inputs/teacher-goal.txt',goal))
                return result
            raise WorkflowError('This is not an ordered mid-test session')
