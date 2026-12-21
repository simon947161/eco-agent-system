'use strict';
// Host adapter tests with a minimal DOM and simulated iframe ready messages.
// This does NOT launch a browser, measure layout, or claim that an iframe rendered.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const C=require('./contract.js'),Controller=require('./controller.js'),dir=__dirname,html=fs.readFileSync(path.join(dir,'index.html'),'utf8');
const bundle=JSON.parse(html.match(/id="safe-bundle" type="application\/json">(.*?)<\/script>/s)[1]);
const source=fs.readFileSync(path.join(dir,'adapter.js'),'utf8');const records=[],started=new Date().toISOString();
async function test(name,fn){try{await fn();records.push({name,status:'PASS'});}catch(e){records.push({name,status:'FAIL',error:e.stack});}}
async function host(){
 const nodes=new Map(),handlers=[],stats={engineLoads:0,queries:0,fetches:0,frames:0},pending=[];let mode='normal',cx;
 const ectx={};vm.createContext(ectx);vm.runInContext(bundle.engineJs,ectx);const E=ectx.RelationshipExplorer;
 function ready(frame,src){
  const frozen=JSON.parse(src.match(/id="frozen">(.*?)<\/script>/s)[1]);
  const initial=JSON.parse(src.match(/window.initialView=(.*?);window.addEventListener/s)[1]);
  const pair=src.match(/kind:"(safe-ready|safe-error)",id:"(view-\d+)"/);
  const registry=src.match(/id="rx-registry">(.*?)<\/script>/s);let result=null,query=null;
  if(registry){query={...E.DEFAULTS,...initial.query};result=E.explore(frozen,JSON.parse(registry[1]).layers[0],query);result.session_attempt=initial.attempts;}
  const view={cursor:initial.cursor,mapLayer:initial.mapLayer,picked:initial.picked,query,attempts:registry?initial.attempts:0,panelResult:result,fingerprint:frozen.receiptSha,date:frozen.dates[initial.cursor]};
  if(mode==='mismatch')view.fingerprint='wrong';
  const message={kind:pair[1],id:pair[2],view,height:900};frame.viewMessage=message;
  const run=()=>handlers.forEach(fn=>fn({data:message,source:frame.contentWindow}));if(mode==='pending')pending.push(run);else queueMicrotask(run);
 }
 class Node{constructor(tag,id){this.tag=tag;this.id=id;this.children=[];this.listeners={};this.dataset={};this.style={};this.value='';this.textContent='';this.checked=false;this.disabled=false;this.attrs={};this.contentWindow={};this.classList={remove:()=>{}};}
  append(...children){for(const c of children){this.children.push(c);c.parent=this;if(this.tag==='head'&&c.tag==='script'){stats.engineLoads++;vm.runInContext(c.textContent,cx);const original=cx.RelationshipExplorer.explore;cx.RelationshipExplorer.explore=(...args)=>{stats.queries++;return original(...args);};}}}
  remove(){if(this.parent)this.parent.children=this.parent.children.filter(n=>n!==this);}
  setAttribute(k,v){this.attrs[k]=v;}
  addEventListener(k,fn){this.listeners[k]=fn;}
  set srcdoc(value){this._srcdoc=value;stats.frames++;ready(this,value);}
  get srcdoc(){return this._srcdoc;}
 }
 for(const id of ['safe-bundle','surface','snapshot','flag','fault','apply','checkpoint','restore','notice','identity','state-summary','replay-time'])nodes.set(id,new Node('node',id));
 nodes.get('safe-bundle').textContent=JSON.stringify(bundle);nodes.get('snapshot').value='current';nodes.get('fault').value='none';
 const document={getElementById:id=>nodes.get(id),createElement:tag=>new Node(tag),head:new Node('head')};
 // Freeze wall clock at the real latest fixture +1h; never falsify the evidence run timestamp.
 const now=Date.parse(JSON.parse(bundle.packets.find(p=>p.id==='current').text).checkedAt)+3600000;
 const Clock=class extends Date{static now(){return now;}};
 cx={document,structuredClone,JSON,Math,Number,Map,setTimeout,clearTimeout,queueMicrotask,Date:Clock,SafeContract:C,SafeController:Controller,addEventListener:(k,fn)=>{if(k==='message')handlers.push(fn);},fetch:()=>{stats.fetches++;throw Error('NETWORK_FORBIDDEN');}};cx.window=cx;vm.createContext(cx);vm.runInContext(source,cx);
 for(let i=0;i<200&&!nodes.get('state-summary').textContent.includes('"flag"');i++)await new Promise(r=>setTimeout(r,5));
 assert(nodes.get('state-summary').textContent.includes('"flag"'),'initial commit did not complete');
 return {nodes,stats,click:async id=>await nodes.get(id).listeners.click(),state:()=>JSON.parse(nodes.get('state-summary').textContent),mode:v=>mode=v,release:()=>{mode='normal';for(const fn of pending.splice(0))fn();},frame:()=>nodes.get('surface').children.find(n=>n.dataset.view===nodes.get('surface').dataset.active)?.children[0],message:(data,source)=>handlers.forEach(fn=>fn({data,source}))};
}
(async()=>{
 const h=await host();
 await test('Default OFF commits existing map without engine load/query/network',()=>{assert.equal(h.state().flag,false);assert.equal(h.stats.engineLoads,0);assert.equal(h.stats.queries,0);assert.equal(h.stats.fetches,0);assert(h.frame().srcdoc.includes('id="map"'));assert(!h.frame().srcdoc.includes('id="explorer"'));});
 await test('OFF derived frame omits panel scripts and form listeners',()=>{assert(!h.frame().srcdoc.includes('el(\'form\').addEventListener'));assert(!h.frame().srcdoc.includes('window.relationshipPrototype='));});
 await test('Flag ON lazy-loads engine and binds fixed snapshot',async()=>{h.nodes.get('flag').checked=true;await h.click('apply');assert.equal(h.state().flag,true);assert.equal(h.state().panelStatus,'DESCRIPTIVE_ONLY');assert.equal(h.stats.engineLoads,1);assert(h.frame().srcdoc.includes('id="explorer"'));});
 await test('Candidate mismatch cannot commit false readiness',async()=>{const before=h.nodes.get('state-summary').textContent,active=h.nodes.get('surface').dataset.active;h.mode('mismatch');await h.click('apply');assert.equal(h.nodes.get('state-summary').textContent,before);assert.equal(h.nodes.get('surface').dataset.active,active);assert(h.nodes.get('notice').textContent.includes('CANDIDATE_VIEW_MISMATCH'));h.mode('normal');});
 for(const fault of ['fetch','hash','render','commit'])await test('Actual adapter '+fault+' injection preserves visible slot and state',async()=>{const before=h.nodes.get('state-summary').textContent,active=h.nodes.get('surface').dataset.active;h.nodes.get('fault').value=fault;await h.click('apply');assert.equal(h.nodes.get('state-summary').textContent,before);assert.equal(h.nodes.get('surface').dataset.active,active);assert.equal(h.nodes.get('notice').dataset.kind,'failure');assert.equal(h.nodes.get('surface').children.length,1);h.nodes.get('fault').value='none';});
 await test('Failure notice retains actual committed cutoff',()=>{assert(h.nodes.get('notice').textContent.includes('2026-12-01'));assert.equal(h.state().cutoff,'2026-12-01');});
 await test('Explicit replay clock makes stale refusal reproducible without changing data',async()=>{const before=h.nodes.get('state-summary').textContent;assert.equal(h.nodes.get('replay-time').textContent,bundle.manifest.replayTimeUTC);h.nodes.get('fault').value='stale';await h.click('apply');assert.equal(h.nodes.get('notice').dataset.kind,'stale');assert.equal(h.nodes.get('state-summary').textContent,before);h.nodes.get('fault').value='none';});
 await test('Checkpoint OFF/ON restore uses exact serialized state',async()=>{await h.click('checkpoint');const before=h.nodes.get('state-summary').textContent;h.nodes.get('flag').checked=false;await h.click('apply');assert.equal(h.state().flag,false);await h.click('restore');assert.equal(h.nodes.get('state-summary').textContent,before);assert.equal(h.nodes.get('notice').dataset.kind,'restored');assert.equal(h.nodes.get('flag').checked,true);});
 await test('Unrelated frame cannot forge ready/navigation messages',()=>{const before=h.nodes.get('state-summary').textContent;h.message({kind:'safe-view',id:h.nodes.get('surface').dataset.active,view:{cursor:0,mapLayer:'rain',picked:null}},{});assert.equal(h.nodes.get('state-summary').textContent,before);});
 await test('Host records existing map navigation receipts',()=>{const frame=h.frame(),msg=structuredClone(frame.viewMessage);msg.kind='safe-view';msg.view.cursor=0;msg.view.date='2026-09-09';msg.view.mapLayer='rain';msg.view.picked='batlow';h.message(msg,frame.contentWindow);assert.equal(h.state().cursor,0);assert.equal(h.state().mapLayer,'rain');assert.equal(h.state().picked,'batlow');});
 await test('Rapid prepared candidates settle and keep only one active frame',async()=>{h.mode('pending');const a=h.click('apply');for(let i=0;i<200&&h.nodes.get('surface').children.length<2;i++)await new Promise(r=>setTimeout(r,2));h.mode('normal');const b=h.click('apply');await b;h.release();await a;assert.equal(h.nodes.get('surface').children.length,1);assert.equal(h.nodes.get('notice').dataset.kind,'ready');});
 await test('Host never requests network during all adapter cases',()=>assert.equal(h.stats.fetches,0));
 const out={status:records.some(r=>r.status==='FAIL')?'FAIL':'PASS',started_utc:started,runtime:process.version,checks:records.length,records,stats:h.stats,scope:'Actual host adapter with minimal DOM and simulated iframe readiness. No browser engine/layout execution. Desktop/mobile NOT_VERIFIED.',index_sha256:await C.hash(C.bytes(html))};fs.writeFileSync(path.join(dir,'evidence/adapter_tests.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify({status:out.status,checks:records.length,failed:records.filter(r=>r.status==='FAIL')},null,2));if(out.status==='FAIL')process.exitCode=1;
})().catch(e=>{console.error(e);process.exitCode=1;});
