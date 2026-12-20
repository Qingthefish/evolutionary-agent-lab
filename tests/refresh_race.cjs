// Offline race regression. Run from project root with node tests/refresh_race.cjs.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const nodes = {}, events = {}, pending = [];
const get = id => nodes[id] ??= {textContent:'',dataset:{},hidden:true};
const document = {getElementById:get,querySelector:()=>({}),querySelectorAll:()=>[],
  visibilityState:'visible',addEventListener:(key,fn)=>events[key]=fn};
let tick;
const context = vm.createContext({document,location:{hash:''},sessionStorage:{getItem:()=>null},
  URLSearchParams,setInterval:fn=>tick=fn,fetch:path=>path==="/api/sessions"?new Promise(()=>{}):new Promise((resolve,reject)=>pending.push({
    fail:reject,reply:(status,data)=>resolve({ok:status===200,status,json:async()=>data})
  }))});
const run = code => vm.runInContext(code,context);
const source = fs.readFileSync(process.argv[2]||'agent_lab/web/static/app.js','utf8');
run(source);
run("current='scene';view={};page=renderOverview=renderTeam=renderConversations=renderStep=showJob=()=>{}");
const state = stage=>({stage,cases:[],tasks:[]});
const flush = ()=>new Promise(resolve=>setImmediate(resolve));
const notice = ()=>get('notice').textContent;
(async()=>{
  for(const status of [400,200]){
    tick();
    const old=pending.shift();
    const manual=get('refresh').onclick();
    pending.shift().reply(200,state(2)); await manual;
    old.reply(status,status===400?{error:'obsolete'}:state(1)); await flush();
    assert.equal(run('view.stage'),2);assert.equal(notice(),'');
  }
  const manual=get('refresh').onclick();
  tick();assert.equal(pending.length,1);
  pending.shift().reply(200,state(2));await manual;
  tick();pending.shift().reply(400,{error:'current failure'});await flush();
  assert.equal(notice(),'current failure');
  tick();pending.shift().reply(200,state(2));await flush();assert.equal(notice(),'');
  tick();document.visibilityState='hidden';events.visibilitychange();
  pending.shift().fail(Object.assign(Error('cancelled'),{name:'AbortError'}));await flush();
  tick();assert.equal(pending.length,0);assert.equal(notice(),'');
  document.visibilityState='visible';events.visibilitychange();
  pending.shift().fail(Error('service offline'));await flush();assert.equal(notice(),'service offline');
  run("error(Error('action failed'))");
  tick();pending.shift().reply(200,state(2));await flush();assert.equal(notice(),'action failed');
  console.log('Refresh races, visibility and error ownership passed');
})().catch(e=>{console.error(e);process.exitCode=1});
