// Optional local DOM integration check. See tests.browser_flow for setup.
'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const {JSDOM}=require('jsdom');
const {url,auth,readOnly,folder}=JSON.parse(fs.readFileSync(0,'utf8'));
async function test(){
 const dom=new JSDOM(await (await fetch(url)).text(),{url:url+'/#key='+auth,runScripts:'outside-only'});
 const w=dom.window,D=w.document,$=id=>D.getElementById(id),q=s=>D.querySelector(s);
 let tick,posts=[];
 w.setInterval=f=>{tick=f};
 w.TextEncoder=TextEncoder;
 w.fetch=async(path,options)=>{
   assert.equal(new URL(path,url).origin,url);
   if(options.method==='POST') posts.push(JSON.parse(options.body));
   return fetch(url+path,{...options,headers:{...options.headers,Origin:url}});
 };
 w.sessionStorage.setItem('agent-lab-scene','{"id":"old"}');
 w.HTMLElement.prototype.scrollIntoView=()=>{};
 w.eval(await (await fetch(url+'/app.js')).text());
 const wait=async(fn,label)=>{
   for(let n=0;n<220;n++){
     await new Promise(ok=>setTimeout(ok,18));
     if($('notice').textContent || $('outcome').classList.contains('error'))throw Error('Operation error '+$('notice').textContent+' '+$('outcome').textContent);
     if(fn())return;
     if(n%4===1)tick();
   }
   throw Error('timeout '+label+', current step='+$('step').textContent+' buttons='+$('buttons').textContent+' notice='+$('notice').textContent);
 };
 const click=id=>$(id).click();
 const step=async title=>{await wait(()=>!$('workspace').hidden&&$('step').textContent===title,title);console.log('OK',title)};
 const submit=async(label,txt)=>{
    if(txt) $('response').value=txt;
    const b=[...$('buttons').children].find(b=>b.textContent===label);
    assert(b,'missing '+label);
    const n=posts.length;
    b.click();
    await wait(()=>posts.length>n && !$('refresh').disabled,'post '+label);
 };
 const change=(id,v)=>{$(id).value=v;$(id).dispatchEvent(new w.Event('change'))};
 const saved=async title=>{
   if($('saved').hidden) click('history');
   await wait(()=>!$('saved').hidden,'history');
   [...$('sessions').children].find(b=>b.textContent.includes(title)).click();
 };
 const exportZip=async()=>{
   click('export');
   await wait(()=>!$('download-area').hidden,'export');
   assert.equal($('download').origin,url);
   const r=await fetch($('download').href);
   assert.equal(r.status,200);assert.equal(Buffer.from(await r.arrayBuffer()).subarray(0,2).toString(),'PK');
   console.log('OK ZIP');
 };
 if(readOnly){
    await saved('Question fixture');await step('Read-only session');
    assert($('home').hidden);assert($('response').disabled);assert.equal($('buttons').children.length,0);
    await exportZip();assert(posts.every(p=>p.action==='export'));w.close();return;
 }
 await wait(()=>!$('start').hidden,'homepage');
 assert.equal(D.querySelectorAll('[data-mode]').length,3);
 assert.equal(q('[data-mode]').dataset.mode,'role_files');
 assert.match(q('[data-mode]').textContent,/Final-test/);
 assert.equal(w.location.hash,'');assert.equal(posts.length,0);
 q('[data-mode=mid_test]').click();assert.equal($('uploads').accept,'.zip');assert($('package-tip').hidden);click('back');
 q('[data-mode=role_files]').click();assert($('goal-label').hidden);
 const file=n=>({name:n,arrayBuffer:async()=>fs.readFileSync(folder+'/'+n),size:100});
 Object.defineProperty($('uploads'),'files',{value:fs.readdirSync(folder).map(file),configurable:true});
 assert(!$('package-tip').hidden);
 $('uploads').dispatchEvent(new w.Event('change'));
 assert.equal($('file-list').children.length,3);
 $('intake-form').dispatchEvent(new w.Event('submit',{cancelable:true}));
 await step('Ready to start');assert($('tasks').textContent.includes('lead editor'));
 console.log('OK classroom file import');
 click('home');q('[data-mode=text]').click();
 Object.defineProperty($('uploads'),'files',{value:[]});
 $('goal').value='Choose a letter and write result.md';
 $('intake-form').dispatchEvent(new w.Event('submit',{cancelable:true}));
 await step('Ready to start');await submit('Start run');await step('Answer a question');
 assert.equal($('action').options.length,1);
 assert.equal(D.querySelectorAll('#workspace textarea').length,1);
 assert.match($('action').options[0].textContent,/Answer a question/);
 q('[data-tab=chat]').click();$('response').value='B';$('response').dispatchEvent(new w.Event('input'));tick();await new Promise(ok=>setTimeout(ok,180));
 assert.equal($('response').value,'B');assert.equal($('buttons').textContent,'Send answer');
 await exportZip();await step('Answer a question');assert.equal($('response').value,'B');
 await submit('Send answer');assert.equal(posts.at(-1).action,'answer');assert.equal(posts.at(-1).text,'B');
 await step('Ready to continue');await submit('Continue run');await step('Review a submission');
 q('[data-tab=work]').click();
 const item=[...D.querySelectorAll('.file summary')].find(x=>x.textContent==='result.md');
 item.click();await wait(()=>q('.preview h1'),'preview');
 assert.equal(q('.preview h1').textContent,'B');assert(!q('.preview img'));
 await submit('Accept','Synthetic scripted check of heading B and literal HTML.');await step('Work complete');await exportZip();
 q('[data-tab=records]').click();assert(q('#events').textContent.includes('succeeded'));
 change('action','1');await submit('Send message','Synthetic context');await wait(()=>$('outcome').textContent==='Message saved.','posted');
 change('action','2');q('#fields input').checked=true;await submit('Create conversation');await wait(()=>$('outcome').textContent==='Conversation created.','private');
 change('action','3');await submit('Save follow-up','Synthetic follow up');await step('Ready to start');
 await saved('Question fixture');await step('Answer a question');
 await submit('Send answer','B');await step('Ready to continue');
 await saved('Approval fixture');await step('Review an action');
 assert($('description').textContent.includes('scratch.txt'));await submit('Approve only');await step('Release an approved action');
 assert.equal(posts.filter(p=>p.action==='release').length,0);
 assert(!$('action-form').checkValidity());q('#buttons button').click();
 assert.equal(posts.filter(p=>p.action==='release').length,0);
 q('#fields input').checked=true;await submit('Release and execute');await wait(()=>$('outcome').textContent.includes('Release processed'),'released');
 await saved('Mid-test');await wait(()=>q('#cases select'),'selector');
 {let picker=q('#cases select');picker.value='newsroom';picker.dispatchEvent(new w.Event('change'));}
 await step('Ready to start');assert(!$('buttons').textContent.includes('Post task 2'));
 await submit('Start run');await step('Review progress');
 assert.equal($('buttons').textContent,'Save guidance');
 assert.equal($('response').disabled,false);
 change('action','1');assert.equal($('buttons').textContent,'End task as failed');
 change('action','0');assert.equal($('buttons').textContent,'Save guidance');
 await submit('Save guidance','Use the files already inspected.');await step('Ready to continue');
 assert.equal(posts.at(-1).action,'resume-progress');
 await exportZip();
 const cases=q('#cases select');
 cases.value=[...cases.options].find(o=>o.value&&o.value!=='newsroom').value;
 cases.dispatchEvent(new w.Event('change'));
 await step('Ready to start');assert($('download-area').hidden);
 await saved('Older model fixture');await step('Saved with a different model');
 assert(!$('home').hidden);assert($('response').disabled);assert.equal($('buttons').children.length,0);
 await exportZip();await step('Saved with a different model');
 console.log('OK submissions',posts.map(p=>p.action||p.mode).join(', '));
 w.close();
}
test().catch(e=>{console.error(e);process.exit(1)});
