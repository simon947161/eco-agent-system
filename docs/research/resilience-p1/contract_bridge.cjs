'use strict';
// Local stdin/stdout bridge to unchanged PR220 modules. No browser or publisher.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const crypto=require('node:crypto');
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const need=(ok,code)=>{if(!ok)throw Error(code);};
const keys=(value,wanted)=>value&&typeof value==='object'&&!Array.isArray(value)&&JSON.stringify(Object.keys(value).sort())===JSON.stringify(wanted.slice().sort());
const pins=JSON.parse(fs.readFileSync(path.join(__dirname,'runtime_pins.json'),'utf8'));
const base=path.resolve(process.argv[2]||'');
for(const name of ['contract.js','controller.js','index.html'])need(sha(fs.readFileSync(path.join(base,name)))===pins[name].sha256,'BASELINE_HASH:'+name);
const C=require(path.join(base,'contract.js')),Controller=require(path.join(base,'controller.js'));
const html=fs.readFileSync(path.join(base,'index.html'),'utf8');
const bundle=JSON.parse(html.match(/<script id="safe-bundle" type="application\/json">(.*?)<\/script>/s)[1]);
const manifestHash=sha(JSON.stringify(bundle.manifest));
const dependencies={pr220:pins['index.html'].head,pr221:pins['durable_model.py'].head,manifest_sha256:manifestHash,index_sha256:pins['index.html'].sha256,contract_sha256:pins['contract.js'].sha256,controller_sha256:pins['controller.js'].sha256};
const fields=['schema','dependencies','provenance','cutoff','checked_at','state_json','state_sha256'];
const stable=x=>JSON.stringify(sort(x));
function sort(x){if(Array.isArray(x))return x.map(sort);if(x&&typeof x==='object')return Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])]));return x;}
function options(value={}){
 need(keys(value,Object.keys(value))&&Object.keys(value).every(k=>['flag','cursor','mapLayer','picked','query','attempts'].includes(k)),'VIEW_KEYS');
 const flag=value.flag??false;need(typeof flag==='boolean','FLAG_TYPE');
 const cursor=value.cursor??83;need(Number.isInteger(cursor)&&cursor>=0&&cursor<84,'CURSOR');
 const mapLayer=value.mapLayer??'soil';need(['soil','deficit','rain','wind','mslp','vpd'].includes(mapLayer),'MAP_LAYER');
 const picked=value.picked??null;need(picked===null||['dinner-plain','batlow','tumut','wagga'].includes(picked),'MAP_SITE');
 const attempts=flag?(value.attempts??1):0;need(Number.isInteger(attempts)&&attempts>=1*flag&&attempts<=20,'QUERY_BUDGET');
 let query=null;
 if(flag){query={...bundle.manifest.defaultQuery,...(value.query??{})};need(keys(query,Object.keys(bundle.manifest.defaultQuery)),'QUERY_KEYS');
  for(const [k,defaultValue] of Object.entries(bundle.manifest.defaultQuery))need(typeof query[k]===typeof defaultValue&&(typeof query[k]!=='number'||Number.isFinite(query[k])),'QUERY_TYPE:'+k);
 }else need((value.query===undefined||value.query===null)&&(value.attempts===undefined||value.attempts===0),'OFF_STATE');
 return {relationshipExplorerEnabled:flag,cursor,mapLayer,picked,query,attempts};
}
async function build(snapshot,view={},fault='none'){
 const packet=bundle.packets.find(x=>x.id===snapshot);need(packet,'FIXTURE_ID');
 let visible=null,engine=null,engineLoads=0,queries=0;
 const explore=(...args)=>{if(!engine){const context={};vm.createContext(context);vm.runInContext(bundle.engineJs,context,{timeout:1000});engine=context.RelationshipExplorer;engineLoads++;}queries++;return engine.explore(...args);};
 const controller=Controller.create({contract:C,manifest:bundle.manifest,
  // Admission replay clock only. Never changes recovery wall-clock freshness.
  now:()=>Date.parse(JSON.parse(packet.text).checkedAt)+3600000,
  fetchSnapshot:async()=>structuredClone(packet),explore,
  renderer:{prepare:async candidate=>{if(fault==='prepare')throw Error('INJECTED_PREPARE');const prior=visible;return {commit(){visible=candidate;if(fault==='switch')throw Error('INJECTED_SWITCH');},rollback(){visible=prior;},discard(){}};}}
 });
 const result=await controller.update(snapshot,options(view));need(result.status==='COMMITTED',result.reason||'CONTROLLER_REFUSAL');
 const state=controller.state();need(stable(visible)===stable(state),'RENDER_STATE_MISMATCH');
 return {state,stats:{contract:'PR220 validatePacket via SafeController.update',raw_arrays:state.proof.rawArrays,engine_loads:engineLoads,exploration_queries:queries,network_requests:0,browser_engine:false}};
}
function envelope(state){const state_json=JSON.stringify(state);return {schema:'climateos.durable-consumer.v1',dependencies,provenance:state.identity,cutoff:state.labels.cutoff,checked_at:state.batch.checkedAt,state_json,state_sha256:sha(state_json)};}
async function validate(e){
 need(keys(e,fields),'ENVELOPE_FIELDS');need(e.schema==='climateos.durable-consumer.v1','ENVELOPE_VERSION');
 need(stable(e.dependencies)===stable(dependencies),'DEPENDENCY_IDENTITY');
 need(typeof e.state_json==='string'&&Buffer.byteLength(e.state_json)<=250000,'STATE_BUDGET');
 need(sha(e.state_json)===e.state_sha256,'STATE_HASH');
 const state=JSON.parse(e.state_json),pin=bundle.manifest.snapshots.find(p=>stable({commit:p.commit,blob:p.blob,sha256:p.sha256})===stable(e.provenance));need(pin,'UNAPPROVED_IDENTITY');
 need(keys(state,['batch','identity','proof','flag','cursor','mapLayer','picked','query','attempts','panelResult','layer','labels','cacheIdentity','queryIdentity']),'STATE_FIELDS');
 const rebuilt=await build(pin.id,{flag:state.flag,cursor:state.cursor,mapLayer:state.mapLayer,picked:state.picked,query:state.query,attempts:state.attempts});
 const expected=envelope(rebuilt.state);
 // Exact canonical producer bytes: recompute every derived label, result and provenance.
 need(e.state_json===expected.state_json,'RECONSTRUCTED_STATE_MISMATCH');
 need(stable(e)===stable(expected),'ENVELOPE_DERIVATION_MISMATCH');
 return {envelope:expected,stats:rebuilt.stats};
}
let input='';process.stdin.setEncoding('utf8');process.stdin.on('data',s=>{input+=s;if(Buffer.byteLength(input)>400000){process.exitCode=2;process.stdin.destroy();}});
process.stdin.on('end',async()=>{try{
 need(Buffer.byteLength(input)<=400000,'INPUT_BUDGET');const req=JSON.parse(input);let result;
 if(req.op==='capture'){const b=await build(req.snapshot,req.view,req.fault);result={envelope:envelope(b.state),stats:b.stats};}
 else {need(req.op==='validate','OPERATION');result=await validate(req.envelope);}
 process.stdout.write(JSON.stringify({status:'VERIFIED_OFFLINE',...result}));
 }catch(e){process.stdout.write(JSON.stringify({status:'REFUSED',reason:/^[A-Z0-9_:.-]+$/.test(e.message)?e.message:'INVALID_INPUT'}));process.exitCode=2;}});
