import assert from 'node:assert/strict';
import test from 'node:test';
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {DatabaseSync} from 'node:sqlite';
import {live,plan,rehearsal,RESERVE} from './monthly.mjs';

const engineDir=process.env.WATERSHED_TEST_ENGINE_DIR
  ? pathToFileURL(process.env.WATERSHED_TEST_ENGINE_DIR.replace(/\/$/,'')+'/')
  : new URL('../../watershed-launch/',import.meta.url);
const {api,RESERVATION,selectTopic}=await import(new URL('engine.mjs',engineDir));
const {cycleApi}=await import(new URL('cycles.mjs',engineDir));
const month='2026-12',now=new Date('2026-12-03T02:00:00Z');
const env={WATERSHED_SITE_TOKEN:'local-fixture',WATERSHED_MONTHLY_CAP_MICRO_USD:'30000',WATERSHED_FUNDED_THROUGH:month};

function harness({empty=false,unsettled=false,ceiling=RESERVE}={}) {
  const db=new DatabaseSync(':memory:');
  db.exec(readFileSync(new URL('schema.sql',engineDir),'utf8'));
  const bound={prepare(sql) {
    const stmt=db.prepare(sql);let params=[];
    return {bind(...values){params=values;return this},first:async()=>stmt.get(...params)??null,
      all:async()=>({results:stmt.all(...params)}),run:async()=>({meta:stmt.run(...params)})};
  }};
  const counts={model:0,metadata:0}, doi='10.1000/verified-fixture';
  const record={DOI:doi,title:['Reservoir storage reliability for irrigation water supply under drought and flood control constraints']};
  const external=async(url,opts)=>{
    const u=new URL(url);
    if(u.origin==='https://api.crossref.org'){
      counts.metadata++;
      return Response.json({status:'ok',message:u.pathname==='/works'?{items:empty?[]:[record]}:record});
    }
    assert.equal(u.href,'https://api.openai.com/v1/responses');
    assert.equal(opts.headers.Authorization,'Bearer offline-test');
    counts.model++;
    const request=JSON.parse(opts.body);
    assert.equal(request.store,false);
    assert.equal(request.model,'gpt-6.1-terra');
    if(unsettled)throw Error('simulated unknown response');
    const text=JSON.stringify({next_question:'如何比较同期灌溉和回流水？',rationale:'需要同期的测量。',candidate_index:0});
    return Response.json({id:'resp_fixture',model:request.model,service_tier:'default',
      usage:{input_tokens:100,output_tokens:20},status:'completed',
      output:[{type:'message',content:[{type:'output_text',text}]}]});
  };
  const service={DB:bound,OPENAI_API_KEY:'offline-test',CLIMATEOS_BUDGET_MICRO_USD:String(ceiling)};
  const fetcher=(url,opts)=>{
    assert.equal(new URL(url).origin,'https://climateos-watershed-launch.minshu.chatgpt.site');
    assert.equal(opts.headers['OAI-Sites-Authorization'],'Bearer local-fixture');
    assert.equal(opts.redirect,'error');
    return cycleApi(new Request(url,opts),service,(req,e)=>api(req,e,external));
  };
  return {fetcher,counts,db};
}
test('offline receipt is byte-reproducible with fixed public sources, month, no network and no model',()=>{
  assert.equal(RESERVE,RESERVATION);
  const bytes=JSON.stringify(rehearsal(month),null,2)+'\n';
  assert.equal(bytes,readFileSync(new URL('offline-2026-12.json',import.meta.url),'utf8'));
  const r=JSON.parse(bytes);
  assert.deepEqual(r.weather_inputs.map(x=>x.rain_mm),[104.4,32]);
  assert.equal(selectTopic(r.job).words,'reservoir storage reliability drought flood');
  assert.equal(r.historical_volume_ml,585000);
  assert.equal(r.historical_percent_of_published_capacity_approx,35.9);
  assert.equal(r.primary_records[1].observed_on,'2025-05-14');
  assert.equal(r.network_calls+r.model_calls,0);
  assert.deepEqual(['2026-12','2027-01','2027-02','2027-03','2027-04'].map(m=>plan(m).topic),
    ['regional-storage','factory','farm','fishery','forest']);
});
test('funding window, allowance, origin credentials and current month gate all requests',async()=>{
  const fetcher=()=>assert.fail('network should not run');
  for(const changes of [{WATERSHED_FUNDED_THROUGH:'2026-11'},{WATERSHED_MONTHLY_CAP_MICRO_USD:'0'},
      {WATERSHED_MONTHLY_CAP_MICRO_USD:'27135'},{WATERSHED_SITE_TOKEN:''}])
    await assert.rejects(live(month,{env:{...env,...changes},now,fetcher}));
  await assert.rejects(live('2025-01',{env,now,fetcher}),/current UTC/);
});
test('parallel and repeat deliveries reuse the same persistent primary and free follow-up',async()=>{
  const h=harness();
  try {
    const args={env,now,fetcher:h.fetcher};
    await Promise.all([live(month,args),live(month,args)]);
    const final=await live(month,args);
    assert.equal(final.status,'awaiting_human_review');
    assert.equal(final.followup_status,'completed');
    assert.equal(final.model_status,'suggestion_only');
    assert.equal(final.billing.estimated_micro_usd,400);
    assert.equal(h.counts.model,1);
    assert.equal(h.db.prepare('select count(*) as n from watershed_runs').get().n,3);
  }finally{h.db.close()}
});
test('empty preflight has zero paid requests; all clients share the workspace aggregate ceiling',async()=>{
  for(const options of [{empty:true},{ceiling:RESERVE-1}]){
    const h=harness(options);
    try{
      const pending=live(month,{env,now,fetcher:h.fetcher});
      if(options.empty)assert.equal((await pending).status,'source_check_incomplete');
      else await assert.rejects(pending,/HTTP 409/);
      assert.equal(h.counts.model,0);
    }finally{h.db.close()}
  }
});
test('uncertain provider result retains the whole reservation and never pays again on replay',async()=>{
  const h=harness({unsettled:true});
  try{
    for(let i=0;i<2;i++){
      const result=await live(month,{env,now,fetcher:h.fetcher});
      assert.equal(result.status,'requires_review');assert.equal(result.billing.held_micro_usd,RESERVE);
    }
    assert.equal(h.counts.model,1);
  }finally{h.db.close()}
});
