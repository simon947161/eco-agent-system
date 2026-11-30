import test from 'node:test';
import assert from 'node:assert/strict';
import { DatabaseSync } from 'node:sqlite';
import { readFileSync } from 'node:fs';
import { agentApi } from './agent-jobs.mjs';
import { createManaged, inspectManaged } from './agent-provider.mjs';

const origin='https://private.example';
const id='399f4ed4-d5ff-45da-8db3-b00c97537bc1';
const input={id, question:'复算两笔公开读数的差值',budget_cents:20,accept_soft_limit:true};
const session={id:'sess_offline',metadata:{climateos_run:id},spend_control:{limit:20,consumed:6},status:'idle',
  usage:{input_tokens:100,output_tokens:30,total_tokens:130}};
function fixture(){
  const conn=new DatabaseSync(':memory:');
  conn.exec(readFileSync(new URL('./schema.sql',import.meta.url),'utf8'));
  function prepare(sql,args=[]){
    const statement=conn.prepare(sql);
    return {bind:(...args)=>prepare(sql,args),first:()=>statement.get(...args)??null,
      all:()=>({results:statement.all(...args)}),run:()=>({meta:statement.run(...args)})};
  }
  return {env:{DB:{prepare},OPENAI_API_KEY:'offline',CLIMATEOS_BUDGET_MICRO_USD:'200000'},
    age:()=>conn.exec("UPDATE watershed_runs SET created_at='2020-01-01T00:00:00Z'")};
}
function call(env,provider,path='',payload){
  const options=payload?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}:{};
  return agentApi(new Request(origin+'/api/agent-jobs'+path,options),env,provider);
}
function history(reported=4){
  const url='https://council.example.org/sample';
  const final={report:'Two published daily readings differ by four ML.',evidence_complete:true,calculation_status:'performed',
    sources:[{title:'Public records',url}],calculations:[{label:'Storage change',operation:'difference',values:[32,28],unit:'ML',reported_result:reported,source_url:url}]};
  return async endpoint=>{
    const path=new URL(endpoint).pathname;
    if(path.endsWith('turns'))return Response.json({data:[{id:'turn_1',status:'completed'}]});
    if(path.endsWith('items'))return Response.json({data:[
      {turn_id:'turn_1',type:'message',status:'completed',role:'assistant',phase:'final_answer',content:[{type:'output_text',text:JSON.stringify(final)}]},
      {turn_id:'turn_1',type:'web_search_call',status:'completed',action:{type:'open_page',url}}]});
    return Response.json(session);
  };
}
test('submits once, survives disconnect, lists on another device and restores a verified receipt',async()=>{
  const {env,age}=fixture();let creates=0;
  const api={createManaged:async()=>{creates++;return session;},inspectManaged:(env,sess,job)=>inspectManaged(env,sess,job,history())};
  const [a,b]=await Promise.all([call(env,api,'',input),call(env,api,'',input)]);
  assert.ok([200,202].includes(a.status)&&[200,202].includes(b.status));assert.equal(creates,1);
  assert.equal((await(await call(env,api)).json()).jobs[0].id,id);
  assert.equal((await call(env,api,'',{...input,id:crypto.randomUUID()})).status,409);
  age();
  const receipt=await(await call(env,api,'/'+id)).json();
  assert.equal(receipt.status,'completed');assert.equal(receipt.session_id,session.id);assert.equal(receipt.sources[0].opened,true);
  assert.equal(receipt.calculations[0].result,4);assert.equal(receipt.calculations[0].verified,true);
  assert.equal(receipt.usage.total_tokens,130);assert.equal(receipt.consumed_cents,6);
  assert.deepEqual(await(await call(env,api,'/'+id)).json(),receipt);assert.equal(creates,1);
});
test('rejects missing consent, missing server funding and credentials before dispatch',async()=>{
  const {env}=fixture();const provider={createManaged:()=>assert.fail('unexpected dispatch')};
  assert.equal((await call(env,provider,'',{...input,accept_soft_limit:false})).status,400);
  assert.equal((await call({...env,OPENAI_API_KEY:''},provider,'',input)).status,409);
  assert.equal((await call({...env,CLIMATEOS_BUDGET_MICRO_USD:'0'},provider,'',input)).status,409);
});
test('reconciles ambiguous remote creation without resubmitting',async()=>{
  const {env,age}=fixture();let creates=0;
  const provider={createManaged:async()=>{creates++;throw Error('lost reply')},lookupManaged:async()=>[session],
    inspectManaged:async()=>({status:'running',detail:''})};
  assert.equal((await(await call(env,provider,'',input)).json()).status,'needs_reconciliation');
  await call(env,provider,'',input);age();
  assert.equal((await(await call(env,provider,'/'+id)).json()).session_id,session.id);assert.equal(creates,1);
});
test('unconfirmed budget is cancelled and cannot produce a completed receipt',async()=>{
  const {env,age}=fixture();let stops=0;
  const provider={createManaged:async()=>({...session,spend_control:{limit:null}}),stopManaged:async()=>{stops++},
    inspectManaged:async()=>({status:'completed',detail:''})};
  await call(env,provider,'',input);age();
  const receipt=await(await call(env,provider,'/'+id)).json();
  assert.equal(stops,1);assert.equal(receipt.status,'partial');assert.equal(receipt.detail,'spend_control_unconfirmed');
});
test('passes the typed spend target and shows a discrepancy in the arithmetic',async()=>{
  const {env}=fixture();
  await createManaged(env,input,async(endpoint,opts)=>{
    const body=JSON.parse(opts.body);
    assert.equal(opts.redirect,'manual');
    assert.match(endpoint,/\/v1\/agents\/sessions$/);assert.equal(body.spend_control.limit,input.budget_cents);
    assert.equal(body.metadata.climateos_run,id);assert.equal(body.agent.tools[0].type,'web_search');
    return Response.json(session);
  });
  const result=await inspectManaged(env,session.id,input,history(5));
  assert.equal(result.status,'partial');assert.equal(result.calculations[0].verified,false);
});

test('a verified legacy pre-dispatch failure can be retried once on the same reservation',async()=>{
  const {env}=fixture();let creates=0;
  const api={createManaged:async()=>{creates++;return session;}};
  const at='2020-01-01T00:00:00.000Z';
  const stored={...input,created_at:at,status:'needs_reconciliation',detail:'legacy_not_dispatched',session_id:null};
  const fingerprint=JSON.stringify(input);
  await env.DB.prepare('INSERT INTO watershed_runs (id,payload,fingerprint,created_at,started_at,status,receipt,held_micro_usd) VALUES(?,?,?,?,?,?,?,?)')
    .bind('@agent/'+id,fingerprint,fingerprint,at,at,stored.status,JSON.stringify(stored),200000).run();
  await Promise.all([call(env,api,'',input),call(env,api,'',input)]);
  const row=await env.DB.prepare('SELECT receipt,held_micro_usd FROM watershed_runs').first();
  assert.equal(creates,1);assert.equal(JSON.parse(row.receipt).session_id,session.id);
  assert.equal(row.held_micro_usd,200000);
});
