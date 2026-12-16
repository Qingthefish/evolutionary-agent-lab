'use strict';
const $ = id => document.getElementById(id);
const token = document.querySelector('meta[name="agent-lab-token"]').content;
let access=new URLSearchParams(location.hash.slice(1)).get('key')||sessionStorage.getItem('agent-lab-access')||'';
if(location.hash){sessionStorage.setItem('agent-lab-access',access);history.replaceState(null,'',location.pathname);}
let current = null, scenario = null, view = null, selected = null, pendingDecision = null, exported = null;
let polling = false;
let readOnly = false;
const previews=new Map();
let sessionRows=[];
function renderSceneFilter(){
  const term=$('scene-filter').value.trim().toLowerCase();
  const matches=sessionRows.filter(scene=>String(scene.title||'').toLowerCase().includes(term));
  $('sessions').replaceChildren();
  for(const scene of matches)$('sessions').append(button(scene.title,()=>openScene(scene.id),'session'));
  if(!matches.length)$('sessions').append(el('p',term?'没有匹配的现场。':'还没有保存的现场。','muted'));
}
$('scene-filter').oninput=renderSceneFilter;
const labels = {pending:'待开始',running:'进行中',waiting_input:'等你回答',waiting_approval:'等你决定',
  succeeded:'已完成',failed:'失败',cancelled:'已取消',not_posted:'尚未发布',
  awaiting_verification:'待检查',provider_uncertain:'服务中断待检查',budget_paused:'额度检查点',progress_paused:'进度检查点'};
function el(tag,text,cls) { const x=document.createElement(tag); if(text!==undefined)x.textContent=text; if(cls)x.className=cls; return x; }
function button(text,fn,cls) {const x=el('button',text,cls);x.type='button';x.onclick=()=>guard(fn);return x;}
function showError(e){$('notice').textContent=e.message||String(e);}
async function guard(fn){try{$('notice').textContent='';await fn();}catch(e){showError(e);}}
async function api(path,data) {
  const options={headers:{'X-Agent-Lab':token,'Authorization':'Bearer '+access},cache:'no-store'};
  if(data!==undefined){options.method='POST';options.headers['Content-Type']='application/json';options.body=JSON.stringify(data);}
  const r=await fetch(path,options);const d=await r.json();if(!r.ok)throw Error(d.error||'操作未完成');return d;
}
function query(extra={}) {return new URLSearchParams({id:current,...(scenario?{case:scenario}:{}),...extra}).toString();}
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
async function list(){
  const data=await api('/api/sessions');readOnly=data.read_only===true;
  $('inspection-note').hidden=!readOnly;$('new-session').disabled=readOnly;
  if(readOnly){$('intake').hidden=true;$('inspection-empty').hidden=!!current;}
  sessionRows=data.sessions;
  renderSceneFilter();
}
async function openScene(id){
  current=id;scenario=null;selected=null;exported=null;sessionStorage.setItem('agent-lab-scene',id);
  $('intake').hidden=true;$('inspection-empty').hidden=true;$('workspace').hidden=false;$('export-result').hidden=true;await refresh();
}
function nextStep(state){
  if(state.job?.running)return null;
  if(state.read_only)return ['仅查看与导出','可以选择任务、打开文件、查看对话和导出结果。待回答、待验收或待执行的事项会保留，本次不会替你作决定。'];
  if(state.job?.error)return ['先检查本次操作','本次操作未完成，请查看上方原因。当前记录保留；检查后再决定下一步。'];
  if(state.attention?.length)return ['先检查服务或运行中断','查看上方原因和处理说明。可以先导出保存的结果与过程；查看和导出不会重发模型请求。'];
  const requests=state.requests||[];
  if(requests.some(r=>r.status==='pending'&&r.kind==='clarification'))
    return ['需要你回答','在“任务与结果”点击“回答这个问题”，用自己的话回答。回答保存后，再点“开始 / 继续运行”。'];
  if(requests.some(r=>r.status==='pending'&&r.kind==='approval'))
    return ['需要你决定','在“任务与结果”核对操作目标和参数，再选择同意或拒绝。同意后仍需单独释放才会执行。'];
  if(requests.some(r=>r.status==='granted_awaiting_release'))
    return ['已批准，尚未执行','核对目标、参数和版本后，才点击“释放并执行已批准操作”。批准本身不会执行操作。'];
  const tasks=state.tasks||[];
  if(tasks.some(d=>d.task.state==='running'&&d.runner?.status==='awaiting_verification'))
    return ['有提交待检查','在“任务与结果”的任务树选中“待检查”的任务，打开文件核对，再检查通过或退回修改。检查后再继续运行。'];
  if(tasks.some(d=>['budget_paused','progress_paused','calling','provider_uncertain'].includes(d.runner?.status)))
    return ['到达运行检查点','先查看过程记录中的暂停或中断原因，保留文件并导出现场。不要反复点击运行或重发。'];
  if(!tasks.length)return state.cases?.length?['先选择原题场景','在上方选择场景，再查看对应题目和任务。']:null;
  const roots=tasks.filter(d=>!d.task.parent);
  if(roots.length&&roots.every(d=>['succeeded','failed','cancelled'].includes(d.task.state))){
    if(state.ordered?.[1]?.state==='not_posted')
      return ['本题已结束，第二题尚未发布','先查看本题状态和文件并导出记录，再按原题要求发布同组第二题。本题失败也会保留在结果中。'];
    return roots.every(d=>d.task.state==='succeeded')?
      ['主任务已完成','先打开提交文件检查，再点“导出结果与过程”保存总览和文件。完成状态不代替内容正确性的判断。']:
      ['任务已结束，含未完成结果','查看失败或取消原因，并导出当时的文件和过程。保留这次结果，不把它当作完成。'];
  }
  return roots.length&&roots.every(d=>d.task.state==='pending')?
    ['任务已保存，尚未开始','点击“开始 / 继续运行”才会调用模型处理任务。只保存题目不会启动团队。']:
    ['等待你继续运行','当前网页没有运行中的任务操作。点击“开始 / 继续运行”推进到下一个检查点；回答、验收和普通聊天不会自行启动任务。'];
}
async function refresh(){
  if(!current)return;
  view=await api('/api/view?'+query());
  readOnly=view.read_only===true;
  $('scene-title').textContent=view.meta.title;
  $('operator-note').textContent=view.meta.operator_note||'真实问答、检查和授权由当前使用者作出；关闭页面不会改变保存状态。';
  const cases=$('cases');cases.replaceChildren();
  if(view.cases.length){
    const select=el('select');select.setAttribute('aria-label','原题场景');select.append(new Option('选择原题场景',''));
    for(const x of view.cases)select.append(new Option(x,x));select.value=scenario||'';
    select.onchange=()=>guard(async()=>{scenario=select.value||null;selected=null;await refresh();});cases.append(select);
  }
  const busy=!!view.job?.running;
  const waiting=(view.requests||[]).some(r=>['pending','granted_awaiting_release'].includes(r.status));
  const working=view.job?.action==='export'?'正在整理已保存的结果和过程；导出不会调用模型。':
    (view.job?.action==='advance'?'团队正在处理任务。页面会刷新保存的记录；不会自动回答、验收或重发。':'正在保存本次操作，请等待记录更新。');
  $('job').textContent=busy?working:
    (view.job?.error?'本次操作已停止：'+view.job.error:(waiting?(readOnly?'保存的任务仍有待处理事项；本次仅查看与导出。':'团队正在等待你的回答或决定，请在“任务与结果”查看。'):''));
  if(view.job?.result?.download&&exported!==view.job.result.download){
    exported=view.job.result.download;$('export-result').hidden=false;$('summary').replaceChildren(doc(view.job.result.summary));
  }
  for(const id of ['advance','export','next'])$(id).disabled=busy||(!view.tasks.length&&(!view.ordered));
  $('next').hidden=!view.ordered;
  if(view.ordered)$('next').disabled=readOnly||busy||!['succeeded','failed','cancelled'].includes(view.ordered[0].state)||view.ordered[1].state!=='not_posted';
  const tasks=view.tasks||[];
  $('advance').disabled=readOnly||busy||!tasks.some(d=>!d.task.parent&&!['succeeded','failed','cancelled'].includes(d.task.state));
  $('attention').replaceChildren();
  for(const n of view.attention||[]){
    const card=el('div',undefined,'card warning');
    card.append(el('strong',n.assignee+' · '+n.title),el('p',n.guidance),
      el('p','本次请求已停止，没有自动重试。'+(n.usage_unknown?'服务未报告本次用量，不能按零用量计算。':'')),
      el('p',n.terminal?'此任务已停止，不能用“继续运行”重新发送。可查看文件并导出完整记录；恢复服务后如需重新尝试，请新建任务并保留本次失败现场。':
        '任务和文件已保留；检查中断情况后，可在下方申请一次新的计数请求。'));
    $('attention').append(card);
  }
  const guidance=nextStep(view);$('guidance').hidden=!guidance;
  $('guidance-title').textContent=guidance?.[0]||'';$('guidance-text').textContent=guidance?.[1]||'';
  if(!tasks.some(t=>t.task.id===selected))selected=tasks.find(t=>!t.task.parent)?.task.id||null;
  $('tasks').replaceChildren();
  for(const d of tasks){
    const t=d.task;const row=el('div',undefined,'card'+(t.id===selected?' selected':''));
    row.append(el('span',labels[d.runner?.status]||labels[t.state]||t.state,'tag'),el('strong',(t.parent?'↳ ':'')+t.assignee),
      el('p',t.title.length>95?t.title.slice(0,95)+'…':t.title),el('small',Math.round(t.elapsed_seconds)+' 秒 · '+(d.runner?.attempts||0)+' 次请求'));
    row.append(button('查看提交与记录',async()=>{selected=t.id;renderDetail();await refresh();}));$('tasks').append(row);
  }
  if(!tasks.length)$('tasks').append(el('p',view.cases.length?'先选择原题场景。':'当前没有任务。'));
  renderDetail();renderRequests(busy);renderChat();
  $('record-json').textContent=JSON.stringify({metrics:view.metrics,ordered:view.ordered,uncertain:view.uncertain,
    tasks:tasks.map(d=>({task:d.task,runner:d.runner,events:d.events,tool_calls:d.tool_calls}))},null,2);
}
function renderDetail(){
  const box=$('detail');box.replaceChildren();const d=view?.tasks.find(t=>t.task.id===selected);
  if(!d){box.append(el('p','选择一个任务查看文件。'));return;}
  box.append(el('h3',d.task.assignee+' · '+(labels[d.task.state]||d.task.state)),el('p',d.task.title));
  for(const f of d.files){
    const item=el('div',undefined,'card');item.append(el('strong',f.path),el('p',f.error||('SHA-256 '+(f.current?.sha256||'无当前版本')),'muted'));
    const previewKey=current+':'+d.task.id+':'+f.path+':'+f.current?.sha256;
    if(f.current&&f.matches_receipt&&!f.error)item.append(button('打开文件',async()=>{
      const result=await api('/api/file?'+query({task:d.task.id,path:f.path}));
      previews.set(previewKey,result.content);renderDetail();
    },'file'));
    if(previews.has(previewKey)){
      const details=el('details');details.open=true;details.append(el('summary',f.path));
      details.append(/\.(md|txt)$/i.test(f.path)?doc(previews.get(previewKey)):el('pre',previews.get(previewKey)));item.append(details);
    }
    box.append(item);
  }
  if(!d.files.length)box.append(el('p','尚无保存的文件。','muted'));
  if(d.runner?.status==='awaiting_verification'&&d.task.state==='running'){
    box.append(button('检查通过',()=>decision({action:'review',task:selected,accept:true,confirmation:d.confirmation},'确认当前提交通过',
      JSON.stringify({task:d.task,files:d.files},null,2),'写明具体检查依据')));
    const proposal=[...(d.events||[])].reverse().find(e=>e.kind==='completion_proposed')?.detail||{};
    const failed=(proposal.unreplaced_failed_subtasks||[]).map(c=>c.id);
    if(failed.length){
      const unoffered=proposal.failed_subtask_unoffered_files||{};
      box.append(el('p','这次提交带有未替换的失败子任务：'+failed.join('，')+'。“检查通过”会被拒绝；确认可以接受时请用“豁免失败子任务并通过”。','muted'));
      box.append(button('豁免失败子任务并通过',()=>decision({action:'review',task:selected,accept:true,waive_failed_subtasks:failed,confirmation:d.confirmation},
        '豁免以下失败子任务并确认通过',JSON.stringify({failed_subtasks:proposal.unreplaced_failed_subtasks,unoffered_files:unoffered},null,2),'写明为什么可以接受这些失败')));
    }
    box.append(button('退回修改',()=>decision({action:'review',task:selected,accept:false,confirmation:d.confirmation},'退回当前提交',
      d.task.title,'写明需要修改的内容')));
  }
  if(!view.job?.running&&['calling','provider_uncertain'].includes(d.runner?.status))
    box.append(button('检查中断后申请重发',()=>decision({action:'resend',task:selected},'允许一次新的、计数的请求',
      '先确认旧运行已停止。前次请求可能已被服务处理；此操作不会重放已执行的工具。','写明检查情况和重发原因')));
  if(readOnly)for(const b of box.querySelectorAll('button'))if(!b.classList.contains('file'))b.disabled=true;
}
function renderRequests(busy){
  const box=$('requests');box.replaceChildren();
  for(const r of view.requests||[]){
    if(!['pending','granted_awaiting_release'].includes(r.status))continue;
    const card=el('div',undefined,'card warning');card.append(el('strong',r.kind==='clarification'?'团队需要你的信息':'关键操作等待你的决定'),el('p',r.prompt));
    if(r.action)card.append(el('pre',JSON.stringify({action:r.action,digest:r.digest,status:r.status},null,2)));
    const bound={request:r.id,confirmation:r.confirmation};
    if(r.kind==='clarification')card.append(button('回答这个问题',()=>decision({action:'answer',...bound},'回答团队的追问',r.prompt,'填写你的回答')));
    else if(r.status==='pending'){
      card.append(button('同意这项操作',()=>decision({action:'approve',...bound},'批准页面显示的精确操作',
        JSON.stringify(r,null,2),'写明决定依据')));
      card.append(button('拒绝',()=>decision({action:'deny',...bound},'拒绝这项操作',JSON.stringify(r,null,2),'写明决定依据'),'danger'));
    }else card.append(button('释放并执行已批准操作',()=>decision({action:'release',...bound},'执行已批准的精确操作',
      JSON.stringify(r,null,2),'确认你已核对目标、参数和版本'),'danger'));
    for(const b of card.querySelectorAll('button'))b.disabled=readOnly||busy;box.append(card);
  }
}
function decision(payload,title,body,label){
  if(readOnly)throw Error('当前仅查看与导出；任务决定已停用。');
  pendingDecision=payload;$('decision-title').textContent=title;$('decision-body').textContent=body;
  const context=$('decision-context');context.replaceChildren();
  const record=$('decision-record');record.hidden=payload.action==='answer';record.open=true;
  if(['approve','deny','release'].includes(payload.action)){
    const request=JSON.parse(body),action=request.action||{},args=action.arguments||{};
    const tools={delete_text:'删除任务文件',git_push:'推送 Git 提交'};
    const fields={path:'目标文件',expected_sha256:'目标文件版本 SHA-256',repository:'代码仓库',remote:'远端',branch:'目标分支',commit:'提交',expected_commit:'预期提交'};
    context.append(el('p','本次操作：'+(tools[action.tool]||action.tool||'关键操作')),el('p',request.prompt));
    const values=el('dl',undefined,'decision-arguments');
    for(const [key,value] of Object.entries(args))values.append(el('dt',fields[key]||key),el('dd',typeof value==='string'?value:JSON.stringify(value)));
    context.append(values,el('p',payload.action==='release'?'确认后将释放并执行上述已批准操作。请再次核对目标、参数和版本。':
      (payload.action==='deny'?'拒绝后，这项请求所在任务及其未完成子任务会被取消。':'本次只记录同意；仍需单独点击“释放并执行已批准操作”，才会执行。')));
    record.open=false;
  }else context.append(el('p',payload.action==='answer'?body:(payload.action==='review'?'先检查本次提交的文件，再记录实际检查依据或修改意见。':'请检查本次操作的具体内容。')));
  $('decision-label').firstChild.textContent=label;$('decision-text').value='';$('decision-text').required=true;$('decision').showModal();
}
async function action(payload){
  if(readOnly&&payload.action!=='export')throw Error('当前仅查看与导出；任务操作已停用。');
  await api('/api/action',{id:current,...(scenario?{case:scenario}:{}),...payload});await refresh();
}
function renderChat(){
  const select=$('chat-select'),prior=select.value;select.replaceChildren();
  for(const chat of view.conversations||[])select.append(new Option(chat.conversation.kind+' · '+chat.conversation.id.slice(0,8),chat.conversation.id));
  if([...select.options].some(o=>o.value===prior))select.value=prior;
  renderFeed();
  const agents=[...new Set((view.conversations||[]).flatMap(c=>c.conversation.members.filter(m=>m.kind==='agent').map(m=>m.id)))];
  const chosen=new Set([...$('people').querySelectorAll('input:checked')].map(x=>x.value));$('people').replaceChildren();
  for(const agent of agents){const label=el('label',agent),check=el('input');check.type='checkbox';check.value=agent;check.checked=chosen.has(agent);label.prepend(check);$('people').append(label);}
  const old=$('assignee').value;$('assignee').replaceChildren();
  const chat=(view.conversations||[]).find(c=>c.conversation.id===select.value);
  for(const m of chat?.conversation.members||[])if(m.kind==='agent')$('assignee').append(new Option(m.id,m.id));
  if([...$('assignee').options].some(o=>o.value===old))$('assignee').value=old;
  $('message-form').hidden=readOnly;
  $('chat-form').hidden=readOnly||view.meta.mode==='mid_test';$('task-form').hidden=readOnly||view.meta.mode==='mid_test';
}
function renderFeed(){
  $('feed').replaceChildren();
  const chat=view?.conversations.find(c=>c.conversation.id===$('chat-select').value);
  const eventNames={created:'提交了任务',started:'开始处理任务',delegated:'分派了子任务',human_requested:'提出了问题或操作请求',
    human_responded:'已记录回答或决定',succeeded:'任务已完成',failed:'任务失败',cancelled:'任务已取消'};
  for(const row of chat?.feed||[]){
    const card=el('div',undefined,'card');card.append(el('small',row.actor||row.sender||row.type,'muted'));
    if(row.body)card.append(doc(row.body));
    else {
      card.append(el('p',eventNames[row.kind]||'任务状态已更新'));
      const request=(view.requests||[]).find(r=>r.id===row.detail?.request);
      if(request)card.append(el('p',request.prompt));
    }
    $('feed').append(card);
  }
}
$('intake-form').onsubmit=e=>{e.preventDefault();guard(async()=>{
  const files=[];for(const file of $('uploads').files){
    if(file.size>1048576)throw Error('单份文件不能超过 1 MiB');
    const bytes=new Uint8Array(await file.arrayBuffer());let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
    files.push({name:file.name,base64:btoa(binary)});
  }
  const result=await api('/api/create',{mode:$('mode').value,goal:$('goal').value,files});
  await list();await openScene(result.id);
});};
$('mode').onchange=()=>{$('goal-label').hidden=$('mode').value!=='text';$('upload-help').textContent=$('mode').value==='role_files'?
  '同时选择 README.md、01_role_initialization.md、02_task.md，或它们的 ZIP。原文与角色保持不变。':($('mode').value==='mid_test'?
  '仅接受已支持的原中期 ZIP；三个场景分别保留原角色与连续两题规则。':'附件限 UTF-8 MD/TXT。创建不调用模型。');};
$('new-session').onclick=()=>{if(readOnly)return;current=null;view=null;sessionStorage.removeItem('agent-lab-scene');$('intake-form').reset();$('mode').onchange();$('intake').hidden=false;$('workspace').hidden=true;};
$('refresh').onclick=()=>guard(refresh);
$('advance').onclick=()=>guard(async()=>{const root=view.tasks.find(d=>!d.task.parent&&!['succeeded','failed','cancelled'].includes(d.task.state));
  if(!root)throw Error('当前没有活动主任务');await action({action:'advance',task:root.task.id});});
$('export').onclick=()=>guard(()=>action({action:'export'}));
$('next').onclick=()=>guard(()=>action({action:'next'}));
$('decision-form').onsubmit=e=>{e.preventDefault();guard(async()=>{
  const p={...pendingDecision,text:$('decision-text').value};$('decision').close();await action(p);});};
$('decision-cancel').onclick=()=>$('decision').close();
$('chat-select').onchange=()=>{renderChat();renderFeed();};
$('message-form').onsubmit=e=>{e.preventDefault();guard(async()=>{await action({action:'message',chat:$('chat-select').value,text:$('message').value});$('message').value='';});};
$('chat-form').onsubmit=e=>{e.preventDefault();guard(()=>action({action:'chat',kind:$('chat-kind').value,
  participants:[...$('people').querySelectorAll('input:checked')].map(x=>x.value)}));};
$('task-form').onsubmit=e=>{e.preventDefault();guard(()=>action({action:'task',chat:$('chat-select').value,assignee:$('assignee').value,goal:$('new-goal').value}));};
$('download').onclick=()=>{location.assign('/result/'+exported);};
for(const b of $('tabs').querySelectorAll('button'))b.onclick=()=>{for(const id of ['work','chat','records'])$(id).hidden=id!==b.dataset.tab;
  for(const x of $('tabs').querySelectorAll('button'))x.classList.toggle('active',x===b);};
guard(async()=>{await list();const last=sessionStorage.getItem('agent-lab-scene');if(last)await openScene(last);});
setInterval(()=>{if(!current||polling||$('decision').open)return;polling=true;guard(refresh).finally(()=>polling=false);},2500);
