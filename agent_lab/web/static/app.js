'use strict';

const formats = {
  mid_test: ['Mid-test', 'Original ZIP', 'Choose the original mid-test archive. You will select one scenario at a time.'],
  role_files: ['Final-test · Classroom task', 'Question files', 'Select README.md, 01_role_initialization.md and 02_task.md together, or one ZIP containing them.'],
  text: ['Custom task', 'Attachments (optional)', 'Use UTF-8 Markdown or plain text. If the goal is blank, the first file becomes the goal.']
};
const labels = {
  pending:'Ready', running:'In progress', waiting_input:'Question', waiting_approval:'Approval',
  succeeded:'Completed', failed:'Failed', cancelled:'Cancelled', not_posted:'Not posted',
  awaiting_verification:'Review', provider_uncertain:'Interrupted', budget_paused:'Limit reached',
  progress_paused:'Paused', calling:'Request in flight', processing:'Processing'
};
const terminal = t => ['succeeded','failed','cancelled'].includes(t.state);
const role = value => value.replaceAll('_',' ');
const short = (s,n=82) => s.length>n ? s.slice(0,n)+'…' : s;
function assisted(d,tasks) {
  if(d.events?.some(e=>['execution_limits_extended','execution_progress_resumed','operator_delivery_only',
    'failed_subtask_waived'].includes(e.kind) || (e.kind==='human_review_recorded' && e.detail.decision==='rejected'))) return true;
  return tasks.some(child=>child.task.parent===d.task.id && assisted(child,tasks));
}
const status = d => d.task.state==='succeeded' && assisted(d,view.tasks) ?
  'Completed with operator assistance' : labels[!terminal(d.task) && d.runner?.status] || labels[d.task.state] || d.task.state;
const proposal = d => [...d.events].reverse().find(e=>e.kind==='completion_proposed')?.detail || {};
const waiting = r => !terminal({state:r.task_state}) && ['pending','granted_awaiting_release'].includes(r.status);
const members = c => c.conversation.members.filter(m=>m.kind==='agent').map(m=>m.id);
const chatName = c => (c.conversation.kind==='private'?'Private':'Group')+' · '+
  short(members(c).map(role).join(', '),50)+' · '+c.conversation.id.slice(0,6);

// Only this queue creates controls that can change a task. Navigation never redirects a decision.
function stepsFor(state) {
  if(state.job?.running && state.job.action==='advance' && !state.read_only && !state.ordered) {
    const index=new Map(state.tasks.map(d=>[d.task.id,d.task]));
    const ready=state.tasks.filter(d=>{
      if(!d.task.parent || terminal(d.task) || d.runner?.status!=='awaiting_verification') return false;
      let root=d.task;
      while(root?.parent) root=index.get(root.parent);
      return root?.id===state.job.task;
    });
    if(ready.length) return ready.map(d=>({kind:'review',title:'Review a submission',
      task:d.task.id,confirmation:d.confirmation,d}));
  }
  if(state.job?.running) return [{kind:'busy', title:state.job.action==='advance'?'Team working':
    state.job.action==='export'?'Preparing ZIP':state.job.action==='other'?'Another scenario is running':'Saving decision'}];
  if(state.read_only) return [{kind:'inspect', title:'Read-only session'}];
  if(state.cases.length && !state.ordered) return [{kind:'choose', title:'Select a scenario'}];
  if(state.model_changed) return [{kind:'archived', title:'Saved with a different model'}];
  const decisions = state.requests.filter(waiting).map(r=>({
    kind:r.kind==='clarification'?'answer':r.status==='pending'?'approve':'release',
    title:r.kind==='clarification'?'Answer a question':r.status==='pending'?'Review an action':'Release an approved action',
    task:r.task, request:r.id, confirmation:r.confirmation, r
  }));
  const active=state.tasks.filter(d=>!terminal(d.task));
  for(const d of active) {
    const code=d.runner?.status;
    const ref={task:d.task.id,confirmation:d.confirmation,d};
    if(code==='awaiting_verification') decisions.push({...ref,kind:'review',title:'Review a submission'});
    if(['provider_uncertain','calling'].includes(code))
      decisions.push({...ref,kind:'resend',title:'Inspect an interrupted request'});
  }
  if(state.extra_attempts) decisions.push({kind:'extend-attempts',title:'Review attempt limit',...state.extra_attempts});
  if(state.paused_tree) {
    const paused=state.paused_tree;
    for(const d of active) {
      if(paused.resumable?.includes(d.task.id))
        decisions.push({kind:'resume-progress',title:'Review progress',task:d.task.id,confirmation:paused.confirmation,d});
      if(paused.handoff?.includes(d.task.id))
        decisions.push({kind:'end-child',title:'Stop child and return to lead',task:d.task.id,confirmation:paused.confirmation,d});
    }
    decisions.push({kind:'close-unfinished',title:'End unfinished task',task:paused.task,confirmation:paused.confirmation});
  }
  if(decisions.length) return decisions.sort((a,b)=>Number(b.kind==='answer')-Number(a.kind==='answer'));
  if(active.some(d=>['budget_paused','progress_paused','processing'].includes(d.runner?.status)) || state.uncertain?.length)
    return [{kind:'paused',title:'Check the saved state'}];
  const choices=active.filter(d=>!d.task.parent).map(d=>({
    kind:'advance', title:d.task.state==='pending'?'Start run':'Continue run', task:d.task.id, confirmation:d.confirmation, d
  }));
  if(!choices.length && state.ordered?.[1]?.state==='not_posted' && terminal(state.ordered[0]))
    choices.push({kind:'next',title:'Post task 2'});
  if(!choices.length) {
    const roots=state.tasks.filter(d=>!d.task.parent);
    const complete=roots.length && roots.every(d=>d.task.state==='succeeded');
    const aided=complete && roots.some(d=>assisted(d,state.tasks));
    choices.push({kind:'done',title:aided?'Completed with operator assistance':
      complete?'Work complete':'Run ended with incomplete work'});
  }
  if(state.conversations.length && (!state.ordered || active.length)) {
    choices.push({kind:'message',title:'Send a message'});
    if(!state.ordered) choices.push({kind:'chat',title:'Create conversation'},{kind:'task',title:'Add a follow-up task'});
  }
  return choices;
}

const $ = id => document.getElementById(id);
const token = document.querySelector('meta[name="agent-lab-token"]').content;
const entry = new URLSearchParams(location.hash.slice(1)).get('key');
if(entry) {
  sessionStorage.setItem('agent-lab-access',entry);
  sessionStorage.removeItem('agent-lab-scene');
}
if(location.hash) history.replaceState(null,'',location.pathname);
const access = sessionStorage.getItem('agent-lab-access') || '';
let current=null, scenario=null, view=null, selected=null, mode=null;
let readOnly=false, writing=false, pendingRead=null, version=0, stepKey='', submitted=null;
let replyDraft=null, preferredChat=null;
let fileKey='', exportKey='', taskKey='', feedKey='', choicesKey='';
const previews=new Map();
let savedSessions=[];

function el(tag,text,cls) {
  const x=document.createElement(tag);
  if(text!==undefined) x.textContent=text;
  if(cls) x.className=cls;
  return x;
}
function button(text,fn,cls) {
  const x=el('button',text,cls);
  x.type='button'; x.onclick=()=>guard(fn); return x;
}
function fold(title,child) {
  const node=el('details');
  node.append(el('summary',title),child); return node;
}
function error(e,source='action') {
  $('notice').dataset.source=source;
  $('notice').textContent=e.message||String(e);
}
async function guard(fn) {
  try { $('notice').textContent=''; await fn(); } catch(e) { error(e); }
}
async function api(path,data) {
  const options={headers:{'X-Agent-Lab':token,'Authorization':'Bearer '+access},cache:'no-store'};
  if(data!==undefined) {
    options.method='POST'; options.headers['Content-Type']='application/json';
    options.body=JSON.stringify(data);
  }
  const r=await fetch(path,options);
  let d;
  try { d=await r.json(); }
  catch { throw Error(`The local service returned an unreadable response (HTTP ${r.status}). Reopen Agent Lab and try again.`); }
  if(!r.ok) throw Error(d?.error||`Unable to complete this action (HTTP ${r.status}).`);
  if(!d||typeof d!=='object'||Array.isArray(d)) throw Error('The local service returned an invalid record.');
  return d;
}
function identity() {return {id:current,...(scenario?{case:scenario}:{})};}
function query(extra={}) {return new URLSearchParams({...identity(),...extra}).toString();}
function prose(tag,text){
  const node=el(tag);let offset=0;
  const pattern=/\\([\\`*{}\[\]()#+\-.!_|>])|\*\*((?:\\.|[^*\\])+?)\*\*/g;
  for(const part of text.matchAll(pattern)){
    node.append(document.createTextNode(text.slice(offset,part.index)));
    if(part[1])node.append(document.createTextNode(part[1]));
    else node.append(el('strong',part[2].replace(/\\([\\`*{}\[\]()#+\-.!_|>])/g,'$1')));
    offset=part.index+part[0].length;
  }
  node.append(document.createTextNode(text.slice(offset)));return node;
}
function doc(text){
  const box=el('div');let table=null,code=null;
  for(const line of text.split('\n')){
    if(line.startsWith('```')){if(code)code=null;else{code=el('pre');box.append(code);}continue;}
    if(code){code.textContent+=line+'\n';continue;}
    if(line.trim().startsWith('|')){
      if(/^\s*\|?[\s:|\-]+\|\s*$/.test(line))continue;
      if(!table){table=el('table');box.append(table);}
      const tr=el('tr');for(const cell of line.trim().replace(/^\||\|$/g,'').split('|'))tr.append(prose('td',cell.trim()));
      table.append(tr);continue;
    }
    table=null;if(!line.trim())continue;
    const h=line.match(/^(#{1,3})\s+(.+)/);box.append(prose(h?'h'+Math.min(3,h[1].length):'p',h?h[2]:line));
  }return box;
}

function page(id) {
  for(const section of ['start','saved','intake','workspace']) $(section).hidden=section!==id;
  $('home').hidden=id==='start'||id==='intake'||readOnly;
  $('history').hidden=id==='saved'||!savedSessions.length;
}
function reset() {
  version++; current=scenario=view=selected=submitted=null;
  stepKey=fileKey=exportKey=taskKey=feedKey=choicesKey='';
  replyDraft=preferredChat=null;
  previews.clear();
  sessionStorage.removeItem('agent-lab-scene');
  $('notice').textContent=$('outcome').textContent='';
  $('download-area').hidden=true;
  $('download').removeAttribute('href');
  $('summary').replaceChildren();
  $('cases').replaceChildren();
  $('chat-select').replaceChildren();
  $('intake-form').reset();
  $('raw').open=false;
  $('record-json').textContent=$('copy-record-status').textContent='';
  tab('work');
}
function choose(format) {
  reset(); mode=format;
  const [name,label,help]=formats[format];
  $('format').textContent=name;
  $('package-tip').hidden=mode!=='role_files';
  $('file-list').replaceChildren();
  $('goal-label').hidden=mode!=='text';
  $('files-label').textContent=label;
  $('uploads').multiple=mode!=='mid_test';
  $('uploads').accept=mode==='mid_test'?'.zip':mode==='role_files'?'.md,.zip':'.md,.txt';
  $('uploads').required=mode!=='text';
  $('upload-help').textContent=help+' Up to 1 MiB per file.';
  page('intake');
  if(mode==='text') $('goal').focus();
}
function sessionName(s) {
  if(s.mode==='mid_test') return 'Mid-test';
  const title=s.title||'';
  // Session metadata stores only the first 80 code points.
  if(Array.from(title).length!==80 || /[.!?。！？]$/u.test(title)) return title;
  return (title.replace(/\s+\S*$/u,'').trimEnd()||title)+'…';
}
function renderSessions() {
  const term=$('scene-filter').value.trim().toLowerCase();
  const filtered=savedSessions.filter(s=>sessionName(s).toLowerCase().includes(term));
  $('sessions').replaceChildren();
  for(const s of filtered) {
    const item=button('',()=>openScene(s.id),'session');
    item.append(el('strong',sessionName(s)),el('small',formats[s.mode][0]+' · '+
      new Date(s.created*1000).toLocaleString('en-GB')));
    $('sessions').append(item);
  }
  if(!filtered.length) $('sessions').append(el('p',term?'No saved sessions match this title.':'No sessions saved here yet.'));
}
async function list() {
  const data=await api('/api/sessions');
  readOnly=data.read_only===true;
  $('inspection').hidden=!readOnly;
  $('setup').hidden=!readOnly;
  savedSessions=data.sessions.sort((a,b)=>b.created-a.created);
  renderSessions();
  return savedSessions;
}
async function openScene(id,which=null) {
  reset(); current=id; scenario=which;
  sessionStorage.setItem('agent-lab-scene',JSON.stringify(identity()));
  page('loading');
  try {await refresh();} catch(e) {reset(); page('saved'); throw e;}
}
async function create() {
  const intakeMode=mode;
  const files=[];
  const inputs=[...$('uploads').files];
  const goal=intakeMode==='text'?$('goal').value:'';
  if(!goal.trim()&&!inputs.length) throw Error('Enter a goal or choose a task file.');
  if(new TextEncoder().encode(goal).length>65536) throw Error('Keep the goal within 64 KiB. Use attachments for longer material.');
  if(inputs.length>16) throw Error('Select at most 16 files.');
  if(intakeMode==='role_files' && !(inputs.length===1 && /\.zip$/i.test(inputs[0].name)) &&
      inputs.map(x=>x.name).sort().join('|')!=='01_role_initialization.md|02_task.md|README.md')
    throw Error(formats.role_files[2]);
  for(const file of inputs) {
    if(file.size>1048576) throw Error('Each file must be at most 1 MiB.');
    const bytes=new Uint8Array(await file.arrayBuffer());
    let binary='';
    for(let i=0;i<bytes.length;i+=8192) binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
    files.push({name:file.name,base64:btoa(binary)});
  }
  const result=await api('/api/create',{mode:intakeMode,goal,files});
  await list(); await openScene(result.id);
}

function tab(name) {
  for(const b of document.querySelectorAll('[data-tab]')) {
    const active=b.dataset.tab===name;
    $(b.dataset.tab).hidden=!active;
    b.setAttribute('aria-pressed',String(active));
  }
  if(!view) return;
  if(name==='chat') renderFeed();
  if(name==='records') renderEvents();
}
function duration(s) {
  const n=Math.floor(s);
  return n<60?n+'s':Math.floor(n/60)+'m '+n%60+'s';
}
function renderOverview() {
  $('scene-title').textContent=sessionName(view.meta);
  $('context').textContent=[formats[view.meta.mode][0],view.meta.model].filter(Boolean).join('  /  ');
  $('operator-note').textContent=view.meta.operator_note||'';
  const cases=$('cases');
  if(view.cases.length && !cases.childElementCount) {
    const picker=el('select');
    picker.setAttribute('aria-label','Scenario');
    picker.append(new Option('Choose scenario',''));
    for(const key of view.cases) picker.append(new Option(key.replaceAll('-',' '),key));
    picker.value=scenario||'';
    picker.onchange=()=>guard(()=>openScene(current,picker.value||null));
    cases.append(picker);
  }
  if(!view.cases.length) cases.replaceChildren();
  const tasks=view.tasks, metrics=$('metrics');
  metrics.replaceChildren();
  if(!tasks.length) return;
  const count=tasks.filter(d=>d.task.state==='succeeded').length;
  const progress=el('progress');
  progress.max=tasks.length; progress.value=count;
  progress.setAttribute('aria-label','Completed tasks including subtasks');
  const agentCount=new Set(tasks.map(d=>d.task.assignee)).size;
  const attempts=tasks.reduce((sum,d)=>sum+(d.runner?.attempts||0),0);
  const children=tasks.filter(d=>d.task.parent).length;
  metrics.append(progress,el('strong',count+' of '+tasks.length+' tasks complete'),
    el('span',agentCount+' agent'+(agentCount===1?'':'s')),
    el('span',children+' subtask'+(children===1?'':'s')),
    el('span',attempts+' model attempt'+(attempts===1?'':'s')));
  if(view.ordered) for(const t of view.ordered) metrics.append(el('small','Task '+t.sequence+' · '+(labels[t.state]||t.state)));
}
function renderTeam() {
  const tasks=view.tasks, box=$('tasks');
  const signature=JSON.stringify([selected,...tasks.map(d=>[d.task.id,status(d),d.runner?.attempts])]);
  if(signature!==taskKey) {
    taskKey=signature; box.replaceChildren();
    const branch=(parent,depth)=>{
      for(const d of tasks.filter(d=>d.task.parent===parent)) {
        const t=d.task;
        const row=button('',()=>{selected=t.id;renderTeam();},'task depth-'+Math.min(4,depth));
        row.setAttribute('aria-pressed',String(selected===t.id));
        row.title=t.title; row.dataset.id=t.id;
        row.append(el('strong',(depth?'↳ ':'')+role(t.assignee)),el('small','','clock'),el('span',status(d),'tag '+t.state));
        box.append(row);
        branch(t.id,depth+1);
      }
    };
    branch(null,0);
  }
  for(const row of box.children) {
    const d=tasks.find(t=>t.task.id===row.dataset.id);
    row.querySelector('.clock').textContent=duration(d.task.elapsed_seconds)+' · '+(d.runner?.attempts||0)+' attempts';
  }
  renderDetail();
}
function renderDetail() {
  const d=view.tasks.find(t=>t.task.id===selected);
  $('detail').hidden=!d;
  if(!d) return;
  const sig=JSON.stringify([selected,d.confirmation,d.events.length,status(d)]);
  if(sig===fileKey) return;
  fileKey=sig;
  const box=$('detail');
  box.replaceChildren(el('h2',role(d.task.assignee)));
  for(const e of d.events) {
    if(e.kind==='operator_stopped_child') box.append(el('p','Stopped by operator · failed. '+e.detail.reason));
    if(e.kind==='partial_artifact_recovered') box.append(el('p','Recovered offer · unreviewed · '+e.detail.path+' · '+e.detail.sha256));
    if(e.kind==='failed_subtask_waived') box.append(el('p','Failure waived by operator · '+e.detail.child));
  }
  box.append(fold('Task description',el('p',d.task.title,'verbatim')));
  const summary=proposal(d).summary;
  if(summary) box.append(fold('Submission summary',doc(String(summary))));
  box.append(el('h3','Files'));
  if(!d.files.length) box.append(el('p','No files yet.','muted'));
  const ordered=[...d.files].sort((a,b)=>Number(a.path.startsWith('inputs/'))-Number(b.path.startsWith('inputs/')));
  for(const f of ordered) {
    const item=el('div',undefined,'file');
    if(!f.current || !f.matches_receipt || f.error) {
      item.append(el('strong',f.path),el('small',f.error||'No matching saved version.'));
    } else {
      const key=[current,scenario,d.task.id,f.path,f.current.sha256].join(':');
      const content=el('div',undefined,'preview');
      const render=text=>content.replaceChildren(/\.md$/i.test(f.path)?doc(text):el('pre',text));
      const details=fold(f.path,content);
      if(previews.has(key)) {details.open=true;render(previews.get(key));}
      details.ontoggle=()=>guard(async()=>{
        if(!details.isConnected) return;
        if(!details.open) {previews.delete(key);return;}
        if(previews.has(key)) return;
        const scope=query();
        content.textContent='Loading…';
        let result;
        try { result=await api('/api/file?'+query({task:d.task.id,path:f.path})); }
        catch(e) {
          if(scope!==query()||!details.open||!details.isConnected) return;
          throw e;
        }
        if(scope!==query()||!details.open||!details.isConnected) return;
        if(result.sha256!==f.current.sha256) {content.textContent='File changed. Refresh before reviewing.';return;}
        previews.set(key,result.content); render(result.content);
      });
      item.append(details,el('small','SHA-256 '+f.current.sha256,'hash'));
    }
    box.append(item);
  }
}

function renderConversations() {
  const chats=view.conversations;
  const sig=JSON.stringify(chats.map(c=>[c.conversation.id,members(c)]));
  if(sig!==choicesKey) {
    choicesKey=sig;
    const select=$('chat-select'), prior=preferredChat||select.value;
    preferredChat=null;
    select.replaceChildren(...chats.map(c=>new Option(chatName(c),c.conversation.id)));
    if(chats.some(c=>c.conversation.id===prior)) select.value=prior;
  }
  if(!$('chat').hidden) renderFeed();
}
function renderFeed() {
  const chat=view.conversations.find(c=>c.conversation.id===$('chat-select').value);
  const sig=JSON.stringify([chat?.conversation.id,chat?.feed.length,view.requests.map(r=>r.status)]);
  if(sig===feedKey) return;
  feedKey=sig;
  const box=$('feed'); box.replaceChildren();
  for(const row of [...(chat?.feed||[])].reverse()) {
    const card=el('div',undefined,'entry');
    card.append(el('small',row.actor||row.sender||row.type));
    if(row.body) card.append(doc(row.body));
    else {
      const request=view.requests.find(r=>r.id===row.detail?.request);
      card.append(el('strong',role(row.kind||'Task update')));
      if(request && row.kind==='human_requested') card.append(doc(request.prompt));
      if(request && row.kind==='human_responded' && typeof request.response==='string') card.append(el('p',request.response));
    }
    box.append(card);
  }
  if(!box.childElementCount) box.append(el('p','No messages yet.'));
}
function renderEvents() {
  const rows=view.tasks.flatMap(d=>d.events.map(e=>({...e,owner:d.task.assignee})));
  rows.sort((a,b)=>b.sequence-a.sequence);
  $('events').replaceChildren(...rows.slice(0,16).map(e=>el('p',role(e.owner)+' · '+role(e.kind),'entry')));
  if($('raw').open) $('record-json').textContent=JSON.stringify({
    metrics:view.metrics, ordered:view.ordered, uncertain:view.uncertain, requests:view.requests,
    tasks:view.tasks.map(({task,runner,events,tool_calls})=>({task,runner,events,tool_calls}))
  },null,2);
}
function selectField(label,options,prior) {
  const node=el('label',label), select=el('select');
  select.append(...options.map(([key,name])=>new Option(name,key)));
  if(options.some(([key])=>key===prior)) select.value=prior;
  node.append(select); $('fields').append(node); return select;
}
function renderStep() {
  const steps=stepsFor(view);
  const key=JSON.stringify([current,scenario,choicesKey,!!view.job?.running,...steps.map(s=>[s.kind,s.task,s.request,s.confirmation,s.title])]);
  if(key===stepKey) return;  // Never replace text, focus or selection on a polling tick.
  stepKey=key;
  const picker=$('action');
  picker.replaceChildren(...steps.map((s,i)=>{
    const owner=s.d?.task.assignee||s.r?.assignee;
    const title=s.kind==='advance' && steps.filter(t=>t.kind==='advance').length>1?
      short(s.d.task.title,36):s.title;
    return new Option(title+(owner?' · '+role(owner):''),String(i));
  }));
  $('action-label').hidden=steps.length===1;
  picker.onchange=()=>renderForm(steps[Number(picker.value)]);
  const keep=steps.findIndex(s=>s.kind==='review' && s.task===replyDraft?.task);
  picker.selectedIndex=Math.max(0,keep);
  renderForm(steps[picker.selectedIndex]);
}
function renderForm(s) {
  const {kind,task,request,confirmation,d,r}=s;
  const buttons=$('buttons'), desc=$('description'), form=$('action-form'), input=$('response');
  buttons.replaceChildren(); desc.replaceChildren(); $('fields').replaceChildren();
  const target=JSON.stringify([kind,task,request,confirmation]);
  input.value=replyDraft?.target===target?replyDraft.text:'';
  input.oninput=()=>{replyDraft={target,task,text:input.value};};
  input.disabled=true; input.maxLength=4096;
  $('response-label').hidden=true;
  $('chat-select').parentNode.hidden=['message','task'].includes(kind);
  $('step-label').textContent=kind==='busy'?'In progress':s.r||['review','resume-progress'].includes(kind)?'Your turn':'Next step';
  $('step').textContent=kind==='advance'?(s.title==='Start run'?'Ready to start':'Ready to continue'):s.title;
  form.onsubmit=e=>e.preventDefault();
  const say=(t)=>desc.append(el('p',t));
  const ask=label=>{
    $('response-label').hidden=false; input.disabled=false; $('prompt').textContent=label;
  };
  const send=(label,build,style='primary')=>{
    const b=el('button',label,style);
    b.type='submit';
    b.build=build;
    buttons.append(b);
  };
  const bound={request,confirmation};
  if(task && selected!==task) {selected=task;tab('work');}
  if(r) desc.append(el('strong',role(r.assignee)),doc(r.prompt));
  if(kind==='answer') {
    ask('Your answer');
    send('Send answer',()=>({action:'answer',...bound}));
  } else if(kind==='approve'||kind==='release') {
    const action=r.action||{};
    desc.append(el('strong',action.tool||'Requested action'),el('pre',JSON.stringify(action.arguments||action,null,2)),
      fold('Exact request and digest',el('pre',JSON.stringify(r,null,2))));
    if(kind==='approve') {
      say('Approval records permission only. Denying cancels the task and unfinished children.');
      send('Approve only',()=>({action:'approve',...bound}));
      send('Deny and cancel',()=>({action:'deny',...bound}),'danger');
    } else {
      say('Approved, still unexecuted. Check the target and version. Releasing runs this action now.');
      const confirmed=el('input'), check=el('label','I checked the exact action and target above.');
      confirmed.type='checkbox'; confirmed.required=true;
      check.prepend(confirmed); $('fields').append(check);
      send('Release and execute',()=>({action:'release',...bound}),'danger');
    }
  } else if(kind==='extend-attempts') {
    say(`The current limit is ${s.before}. Delivery recovery allows existing evidence, assembly, targeted checks and submission only. Export now or increase once to ${s.after}. Review paused children before continuing. No automatic requests.`);
    ask('Why does the remaining work need more attempts?');
    send(`Increase limit to ${s.after}`,()=>({action:kind,task,confirmation,before:s.before,after:s.after}));
  } else if(kind==='review') {
    say(stepsFor(view).filter(x=>x.kind==='review').length+' pending review(s).'+
      (view.job?.running?' Other work continues. Returned work can run again in this session.':''));
    const proposed=proposal(d), failed=proposed.unreplaced_failed_subtasks||[];
    desc.append(el('strong',role(d.task.assignee)),doc(String(proposed.summary||d.task.title)));
    say('Check the files for this submission before deciding.');
    desc.append(button('Inspect submission',()=>{
      selected=task;tab('work');renderTeam();$('detail').scrollIntoView({block:'nearest'});
    },'plain'));
    desc.append(fold('Submission and file versions',el('pre',JSON.stringify({task:d.task,files:d.files},null,2))));
    ask('What did you check, or what needs fixing?');
    const base={action:'review',task,confirmation};
    if(failed.length) {
      say('These failed subtasks have no replacement. A waiver accepts the listed failures.');
      desc.append(el('pre',JSON.stringify({failed,unoffered:proposed.failed_subtask_unoffered_files},null,2)));
      send('Waive listed failures and accept',()=>({...base,accept:true,waive_failed_subtasks:failed.map(c=>c.id)}),'danger');
    } else send('Accept',()=>({...base,accept:true}));
    if(!view.job?.running && ['role_files','mid_test'].includes(view.meta?.mode) && d.task.parent && !failed.length &&
       !view.tasks.some(x=>x.task.parent===d.task.parent && x.task.id!==task && !terminal(x.task))) {
      say('Acceptance feedback goes to the parent. Delivery only blocks new delegation and Python runs until a parent revision is requested.');
      send('Accept and request delivery only',()=>({...base,accept:true,delivery_only:true}),'secondary');
    }
    send('Return for revision',()=>({...base,accept:false}),'secondary');
  } else if(kind==='resend') {
    say('Check that the previous run has stopped. The provider may already have processed it. A new attempt counts against the allowance when you continue.');
    ask('What did you verify, and why retry?');
    send('Allow one new attempt',()=>({action:kind,task,confirmation}),'danger');
  } else if(kind==='resume-progress') {
    desc.append(el('strong',role(d.task.assignee)),doc(d.task.title));
    say(d.runner.stop_reason||'The agent paused for review.');
    say('Check the files and activity. Saving guidance keeps the current limits. Choose Continue run when ready.');
    ask('What should the agent try next?');
    if(['role_files','mid_test'].includes(view.meta?.mode) && d.task.parent) {
      say('Handoff only allows up to 8 more attempts within existing limits. No new tests or delegation. Normal work restores the original tools.');
      send('Finalize / handoff only',()=>({action:kind,task,confirmation,finalize_only:true}));
      send('Authorize normal work',()=>({action:kind,task,confirmation}),'secondary');
    } else send('Save guidance',()=>({action:kind,task,confirmation}));
  } else if(kind==='end-child') {
    const picks=[];
    say('Optional recovery. Only selected versions will be offered to the parent as unreviewed partial work.');
    for(const f of d.files.filter(f=>f.current && f.matches_receipt && f.versions && !f.error)) {
      const label=el('label',f.path+' · '+f.current.sha256,'verbatim'), check=el('input');
      check.type='checkbox';label.prepend(check);$('fields').append(label);
      picks.push({check,path:f.path,sha256:f.current.sha256});
    }
    say('This marks the paused child failed and restricts the lead to delivery with existing evidence. The lead still needs review and an explicit failure waiver. Export first.');
    ask('Why stop the child and request handoff?');
    send('Mark child failed and return to lead',()=>({action:kind,task,confirmation,
      recover:picks.filter(p=>p.check.checked).map(({path,sha256})=>({path,sha256}))}),'danger');
  } else if(kind==='close-unfinished') {
    say('Inspect and export the work first. Ending this task marks it failed and cancels unfinished subtasks. This cannot be undone.');
    ask('Why stop here?');
    send('End task as failed',()=>({action:kind,task,confirmation}),'danger');
  } else if(kind==='advance') {
    if(view.tasks.filter(t=>!t.task.parent).length>1) desc.append(el('strong',short(d.task.title,150)));
    say('The team will run until it needs your input or reaches a checkpoint.');
    send(s.title,()=>({action:kind,task,confirmation}));
  } else if(kind==='next') {
    say('Task 1 has ended. Task 2 uses the same team. Its run starts separately.');
    send('Post task 2',()=>({action:kind}));
  } else if(kind==='message'||kind==='task') {
    const chats=view.conversations;
    input.oninput=null; input.value='';
    const recipient=selectField('Send to',chats.map(c=>[c.conversation.id,chatName(c)]),$('chat-select').value);
    let assignee;
    const update=()=>{
      if(assignee) assignee.parentNode.remove();
      $('chat-select').value=recipient.value;
      tab('chat');
      if(kind==='task') assignee=selectField('Lead agent',members(chats[recipient.selectedIndex]).map(m=>[m,role(m)]));
    };
    recipient.onchange=()=>{input.value='';update();};update();
    if(kind==='message') {
      say('Messages stay in this conversation. They do not start a run.');
      ask('Message'); send('Send message',()=>({action:kind,chat:recipient.value}));
    } else {
      ask('Follow-up goal'); input.maxLength=65536;
      send('Save follow-up',()=>({action:kind,chat:recipient.value,assignee:assignee.value,goal:input.value}));
    }
  } else if(kind==='chat') {
    const type=selectField('Conversation type',[['private','Private · one agent'],['group','Group · multiple agents']]);
    const agents=new Set(view.conversations.flatMap(members));
    const group=el('fieldset'); group.append(el('legend','Participants'));
    for(const agent of agents) {
      const label=el('label',role(agent)), check=el('input');
      check.type='checkbox'; check.value=agent; label.prepend(check); group.append(label);
    }
    $('fields').append(group);
    send('Create conversation',()=>{
      const participants=Array.from(group.querySelectorAll('input:checked'),x=>x.value);
      if(type.value==='private'?participants.length!==1:participants.length<2) throw Error('Check the number of participants.');
      return {action:kind,kind:type.value,participants};
    });
  } else {
    const hints={
      inspect:'Open files, read conversations or export a ZIP. All decisions remain on hold.',
      archived:'You can inspect these files and export a ZIP. Start a new task to use the current model.',
      busy:'Progress updates here automatically. You can inspect the saved records while you wait.',
      choose:'Each scenario keeps its own team and two tasks in order.',
      paused:'Inspect Activity and export the current files. No request will be resent automatically.',
      done:'Check the files and export a ZIP with the results and activity record.'
    };
    say(hints[kind]);
  }
  if(task) renderTeam();
  $('step').closest('aside').scrollTop=0;
  form.onsubmit=e=>{
    e.preventDefault();
    const submit=e.submitter;
    if(!submit?.build || !buttons.contains(submit) || !form.reportValidity()) return;
    guard(async()=>{
      if(!input.disabled&&!input.value.trim()) throw Error('Please write a response first.');
      const payload=submit.build();
      if(!input.disabled && kind!=='task') payload.text=input.value;
      await action(payload);
    });
  };
}
function showJob(job) {
  const message=$('outcome');
  message.className=job.error?'error':'';
  const outcomes={answer:'Answer recorded. Continue when ready.',approve:'Permission recorded. Execution still requires release.',
    deny:'Request denied.',release:'Release processed. Check Activity for the outcome.',review:'Review recorded.',
    message:'Message saved.',chat:'Conversation created.',task:'Follow-up saved.',resend:'Decision saved. Continue to make a new attempt.',
    'end-child':'Child marked failed. Review existing files before continuing.','extend-attempts':'Limit increased. No requests sent.',
    next:'Task 2 posted.','close-unfinished':'Task closed as failed.','resume-progress':'Guidance saved. Continue when ready.'};
  message.textContent=job.running?'':job.error||outcomes[job.action]||'';
  if(job.result?.download && exportKey!==job.result.download) {
    exportKey=job.result.download;
    $('download-area').hidden=false;
    $('download').href='/result/'+exportKey;
    $('summary').replaceChildren(doc(job.result.summary.replace(/^# Result overview .*/, '# Result overview')));
  }
  const attention=$('attention'); attention.replaceChildren();
  for(const n of view.attention||[]) {
    const card=el('div',undefined,'note');
    card.append(el('strong',role(n.assignee)+' · '+n.title),el('p',n.guidance));
    if(n.usage_unknown) card.append(el('small','Usage for this attempt is unknown.'));
    attention.append(card);
  }
}
async function refresh(automatic=false) {
  if(!current) return;
  const epoch=++version;
  pendingRead={epoch,automatic};
  let state;
  try { state=await api('/api/view?'+query()); }
  catch(e) {
    if(epoch!==version) return;
    if(!view) throw e; // Initial open still needs openScene's failure handling.
    const notice=$('notice');
    if(!notice.textContent||notice.dataset.source==='refresh') error(e,'refresh');
    return;
  } finally {
    if(pendingRead?.epoch===epoch) pendingRead=null;
  }
  if(epoch!==version) return;
  if($('notice').dataset.source==='refresh') $('notice').textContent='';
  view=state;
  readOnly=view.read_only;
  const job=view.job||{};
  if(submitted && !job.running) {
    if(!job.error) {
      stepKey='';
      if(submitted!=='export') replyDraft=null;
      if(job.result?.chat && submitted==='chat') {
        preferredChat=job.result.chat;
        choicesKey='';
      }
      if(['advance','next','review','task'].includes(submitted)) selected=null;
    }
    submitted=null;
  }
  if(!view.tasks.some(d=>d.task.id===selected)) selected=view.tasks.find(d=>!d.task.parent)?.task.id||null;
  page('workspace');
  $('board').hidden=!!(view.cases.length&&!view.ordered);
  $('export').disabled=!!job.running||!view.tasks.length;
  if(job.running || !job.result?.download) {exportKey='';$('download-area').hidden=true;}
  renderOverview(); renderTeam(); renderConversations(); renderStep(); showJob(job);
  if(!$('records').hidden) renderEvents();
}
async function exclusive(fn) {
  if(writing) return;
  writing=true;
  const controls=Array.from(document.querySelectorAll('button:not(:disabled),select:not(:disabled)'));
  for(const control of controls) control.disabled=true;
  try {await fn();}
  finally {
    writing=false;
    for(const control of controls) control.disabled=false;
    $('export').disabled=!!view?.job?.running||!view?.tasks.length;
  }
}
async function action(payload) {
  if(readOnly&&payload.action!=='export') throw Error('Read-only session.');
  if(view.job?.running && payload.action!=='review') throw Error('Wait for the current operation to finish.');
  await exclusive(async()=>{
    version++;
    $('outcome').textContent='';
    const result=await api('/api/action',{...identity(),...payload});
    if(result.review_saved) {replyDraft=null;stepKey='';}
    else submitted=payload.action;
    await refresh();
  });
}
for(const b of document.querySelectorAll('[data-mode]')) b.onclick=()=>choose(b.dataset.mode);
for(const b of document.querySelectorAll('[data-tab]')) b.onclick=()=>tab(b.dataset.tab);
$('home').onclick=$('back').onclick=()=>{reset();page('start');};
$('scene-filter').oninput=renderSessions;
$('history').onclick=()=>guard(async()=>{reset();await list();page('saved');});
$('uploads').onchange=()=>{
  const files=Array.from($('uploads').files);
  $('file-list').replaceChildren(...files.map(f=>el('span',f.name)));
};
$('refresh').onclick=()=>guard(refresh);
$('chat-select').onchange=renderFeed;
$('raw').ontoggle=()=>{if($('raw').open) renderEvents();};
$('copy-record').onclick=()=>guard(async()=>{
  const status=$('copy-record-status');
  status.textContent='';
  const record=$('record-json').textContent;
  if(!record) throw Error('Open a saved activity record before copying.');
  if(!navigator.clipboard?.writeText) throw Error('Copy is unavailable here. Select the activity text to copy it manually.');
  await navigator.clipboard.writeText(record);
  status.textContent='Activity record copied.';
});
$('export').onclick=()=>guard(()=>action({action:'export'}));
$('intake-form').onsubmit=e=>{e.preventDefault();guard(()=>exclusive(create));};
guard(async()=>{
  const sessions=await list();
  page(readOnly?'saved':'start');
  let last;
  try {last=JSON.parse(sessionStorage.getItem('agent-lab-scene'));} catch { /* Old tab. */ }
  if(sessions.some(s=>s.id===last?.id)) await openScene(last.id,last.case);
  else sessionStorage.removeItem('agent-lab-scene');
});
function poll() {
  if(!current||!view||pendingRead?.epoch===version||writing||document.visibilityState==='hidden') return;
  refresh(true).catch(error);
}
document.addEventListener('visibilitychange',()=>{
  if(document.visibilityState==='hidden') {
    // Invalidate only an automatic read, never an action or a manual refresh.
    if(pendingRead?.automatic && pendingRead.epoch===version) version++;
  } else poll();
});
setInterval(poll,2500);
