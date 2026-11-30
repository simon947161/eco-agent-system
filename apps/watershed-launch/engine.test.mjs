import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {DatabaseSync} from "node:sqlite";
import {api,RESERVATION,selectTopic} from "./engine.mjs";

function database(){
  const conn=new DatabaseSync(":memory:");
  conn.exec(readFileSync(new URL("./schema.sql",import.meta.url),"utf8"));
  return {prepare(sql){
    let params=[];
    const stmt=conn.prepare(sql);
    return {bind(...v){params=v;return this;},async first(){return stmt.get(...params)??null;},
      async all(){return {results:stmt.all(...params)};},async run(){return {meta:stmt.run(...params)};}};
  }};
}
const defaultJob={id:"public-1",language:"en",mode:"public",site:"Pilot Farm",service:"Fresh water",change:"Less irrigation pumping",question:"Did river flow increase?"};
const meta=()=>Response.json({status:"ok",message:{items:[{DOI:"10.1000/example",title:["River gauging and irrigation return flow measurements"],published:{"date-parts":[[2026]]}}]}});
function provider(overrides={}){
  return Response.json({id:"resp_fixture",model:"gpt-6.1-terra",service_tier:"default",usage:{input_tokens:100,output_tokens:20},status:"completed",
    output:[{type:"message",content:[{type:"output_text",text:JSON.stringify({next_question:"How much water reached the downstream gauge?",rationale:"Compare matching periods.",candidate_index:0})}]}],...overrides});
}
function send(env,job=defaultJob,fetcher=meta,headers={}) {
  return api(new Request("https://private.example/api/runs",{method:"POST",headers:{"content-type":"application/json",...headers},body:JSON.stringify(job)}),env,fetcher);
}
const get=(path,env)=>api(new Request("https://private.example"+path),env);
const modelJob={...defaultJob,id:"paid-1",mode:"model"};
const configured=()=>({DB:database(),OPENAI_API_KEY:"offline-fixture",CLIMATEOS_BUDGET_MICRO_USD:String(RESERVATION)});

test("real sqlite, public question, provenance, history and idempotent replay",async()=>{
 const env={DB:database()};let calls=0;
 const fetcher=async(url)=>{calls++; const u=new URL(url);assert.equal(u.hostname,"api.crossref.org");assert.ok(!decodeURIComponent(url).includes(defaultJob.site));return meta();};
 const first=await send(env,defaultJob,fetcher);assert.equal(first.status,201);
 const receipt=await first.json();assert.equal(receipt.discovery.status,"found");assert.equal(receipt.discovery.candidates[0].year,2026);
 assert.equal(receipt.site.service,defaultJob.service);assert.equal(receipt.environment.conclusion,"DATA_NOT_READY");
 assert.match(receipt.contribution.input_sha256,/^[0-9a-f]{64}$/);assert.match(receipt.discovery.result_sha256,/^[0-9a-f]{64}$/);
 const next=await send(env,defaultJob,fetcher);assert.equal(next.status,200);assert.deepEqual(await next.json(),receipt);assert.equal(calls,1);
 assert.deepEqual(await(await get("/api/runs/public-1",env)).json(),receipt);assert.equal((await(await get("/api/runs",env)).json()).runs.length,1);
 assert.equal((await send(env,{...defaultJob,site:"Other farm"},fetcher)).status,409);
 assert.equal((await get("/api/runs/missing",env)).status,404);
});

test("atomic cap and unique IDs before any paid request", async()=>{
 const env=configured();let grant,mark;const gate=new Promise(r=>grant=r);const entered=new Promise(r=>mark=r);let n=0;
 const fetcher=async(url,options)=>{
   if(url.includes("crossref.org")) {mark();await gate;return meta();}
   n++; const optionsBody=JSON.parse(options.body);
   assert.equal(optionsBody.store,false);assert.equal(optionsBody.max_output_tokens,512);assert.equal(optionsBody.tools,undefined);
   assert.ok(!options.body.includes(modelJob.site));return provider();
 };
 const first=send(env,modelJob,fetcher);await entered;
 assert.equal((await(await get("/api/status",env)).json()).model_ready,false);
 const [again,other]=await Promise.all([send(env,modelJob,fetcher),send(env,{...modelJob,id:"other"},fetcher)]);
 assert.equal(again.status,202);assert.equal((await other.json()).error,"budget_exhausted");
 grant();const receipt=await(await first).json();assert.equal(n,1);assert.equal(receipt.model.status,"suggestion_only");
 assert.deepEqual(receipt.billing,{held_micro_usd:0,estimated_micro_usd:400});
 assert.equal((await send(env,{...modelJob,id:"other"},fetcher)).status,409);
 assert.equal(n,1);
});

test("unknown provider outcome retains hold across API invocations",async()=>{
 const env=configured();let n=0;
 const bad=async url=>{if(url.includes("crossref.org")) return meta();n++;throw Error("simulated-timeout")};
 const result=await(await send(env,modelJob,bad)).json();
 assert.equal(result.status,"needs_reconciliation");assert.equal(result.billing.held_micro_usd,RESERVATION);
 assert.equal((await send(env,modelJob,bad)).status,200);assert.equal(n,1);
 assert.equal((await send(env,{...modelJob,id:"other"},bad)).status,409);
 const untrusted=await(await send(configured(),modelJob,async url=>url.includes("crossref.org")?meta():provider({service_tier:"priority"}))).json();
 assert.equal(untrusted.billing.held_micro_usd,RESERVATION);
});

test("failed or empty public lookup stays explicit; provider is skipped when offline",async()=>{
 let count=0;const env=configured();
 const r=await(await send(env,modelJob,async()=>{count++;throw Error("network unavailable");})).json();
 assert.equal(count,1);assert.equal(r.discovery.status,"unavailable");assert.equal(r.status,"partial");assert.equal(r.billing.held_micro_usd,0);
 const none=await(await send(env,defaultJob,()=>Response.json({status:"ok",message:{items:[]}}))).json();
 assert.equal(none.discovery.status,"empty");assert.equal(none.discovery.candidates.length,0);
 const off=await send({DB:database()},modelJob,()=>assert.fail("no network before authorization"));
 assert.equal((await off.json()).error,"model_not_configured");
});

test("legitimate questions on the charter, review and physical service get distinct metadata queries",()=>{
 const topics=["How does a watershed charter sustain funding?","谁还没有参加公众参与？","如何保护数据隐私？","能否独立复核？","Which paired gauging stations are comparable?","What about methane in wastewater?","What are the heat recovery opportunities?"];
 assert.equal(new Set(topics.map(question=>selectTopic({...defaultJob,question}).words)).size,topics.length);
 assert.notEqual(selectTopic({...defaultJob,question:"Verify evidence: compare sources"}).words,
   selectTopic({...defaultJob,question:"Verify coverage: compare sources"}).words);
});

test("cross-site mutation, non-JSON, invalid and oversized input rejected before lookup",async()=>{
 const env=configured(), fetcher=()=>assert.fail("network");
 assert.equal((await send(env,defaultJob,fetcher,{origin:"https://other.example"})).status,403);
 assert.equal((await send(env,defaultJob,fetcher,{"sec-fetch-site":"cross-site"})).status,403);
 assert.equal((await send(env,defaultJob,fetcher,{"content-type":"text/plain"})).status,415);
 assert.equal((await send(env,{...defaultJob,id:"../bad"},fetcher)).status,400);
 assert.equal((await send(env,{...defaultJob,site:"s".repeat(10000)},fetcher)).status,400);
});

test("expired public work is recoverable with lease fencing; expired paid work is never reissued", async()=>{
 const env=configured();let mark,release;
 const signal=new Promise(r=>mark=r),gate=new Promise(r=>release=r);
 const first=send(env,defaultJob,async()=>{mark();await gate;return meta();});await signal;
 await env.DB.prepare("UPDATE watershed_runs SET started_at=? WHERE id=?").bind("2020-01-01T00:00:00Z",defaultJob.id).run();
 assert.equal((await(await get("/api/runs/"+defaultJob.id,env)).json()).status,"retry_available");
 const replacement=await(await send(env,defaultJob,()=>Response.json({status:"ok",message:{items:[]}}))).json();
 assert.equal(replacement.discovery.status,"empty");
 release();const stale=await(await first).json();assert.deepEqual(stale,replacement);
 let mark2,release2;const signal2=new Promise(r=>mark2=r),gate2=new Promise(r=>release2=r);
 const second=send(env,modelJob,async url=>{if(url.includes("crossref.org"))return meta();mark2();await gate2;return provider();});await signal2;
 await env.DB.prepare("UPDATE watershed_runs SET started_at=? WHERE id=?").bind("2020-01-01T00:00:00Z",modelJob.id).run();
 const ambiguous=await(await send(env,modelJob,()=>assert.fail("never redispatch on ambiguity"))).json();
 assert.equal(ambiguous.status,"needs_reconciliation");assert.equal(ambiguous.billing.held_micro_usd,RESERVATION);
 release2();await second;
});

test("only verified parent DOI enters a source-specific lookup; reference works remain leads",async()=>{
 const env={DB:database()};await send(env);
 const child={...defaultJob,id:"step-two",parent_id:defaultJob.id,source_doi:"10.1000/example",question:"Verify evidence: Which river gauge matches the period?"};
 const urls=[];
 const receipt=await(await send(env,child,async url=>{
   urls.push(url);
   if(new URL(url).pathname==="/works") return meta();
   return Response.json({status:"ok",message:{DOI:child.source_doi,reference:[{DOI:"10.1000/prior"},{DOI:"not a doi"}]}});
 })).json();
 assert.equal(urls.length,2);assert.equal(receipt.discovery.source_check.status,"record_matched");
 assert.deepEqual(receipt.discovery.source_check.reference_dois,["10.1000/prior"]);
 assert.equal(receipt.contribution.parent_id,defaultJob.id);assert.equal(receipt.environment.conclusion,"DATA_NOT_READY");
 assert.equal((await send(env,{...child,id:"unrelated",source_doi:"10.1000/unknown"},()=>assert.fail("not authorised"))).status,400);
});
test("paid next question validated, invalid suggestion never dispatched and usage still counted",async()=>{
 const calc=async(response)=>await(await send(configured(),modelJob,async url=>url.includes("crossref")?meta():response)).json();
 const ok=await calc(provider());assert.equal(ok.model.candidate_doi,"10.1000/example");assert.ok(ok.model.next_question.endsWith("?"));
 const bad=await calc(provider({output:[{type:"message",content:[{type:"output_text",text:"unstructured suggestion"}]}]}));
 assert.equal(bad.model.status,"incomplete");assert.equal(bad.billing.held_micro_usd,0);assert.equal(bad.billing.estimated_micro_usd,400);
});

test("Crossref title screens exclude cross-domain QA and count duplicates",async()=>{
 const env={DB:database()};
 const records=titles=>Response.json({status:"ok",message:{items:titles.map((title,i)=>({DOI:"10.1000/test"+i,title:[title]}))}});
 const job={...defaultJob,question:"Do citizen science studies record water quality?"};
 const r=await(await send(env,job,(url)=>{
   const q=new URL(url);assert.equal(q.searchParams.get("query.title"),"citizen science water quality monitoring");
   return records(["Monarch butterflies and citizen science","Bioinformatics for citizen science","Monitoring water quality: a citizen science success story","Monitoring water quality: a citizen science success story","Water quality in a lake"]);
 })).json();
 assert.equal(r.discovery.candidates.length,1);assert.equal(r.discovery.screening.excluded,3);assert.equal(r.discovery.screening.duplicates,1);
 const bad=await(await send(env,{...job,id:"no-match",question:"Verify evidence: Can volunteers reproduce the water quality result?"},()=>records(["Quality assurance in patient-specific software","Citizen science: Monarch butterflies"]))).json();
 assert.equal(bad.discovery.status,"empty");assert.equal(bad.discovery.screening.excluded,2);
});

test("Crossref retries a brief 429 once and honours a longer backoff",async()=>{
 let hits=0;
 const env={DB:database()};
 const first=await(await send(env,defaultJob,()=>++hits===1?new Response("",{status:429,headers:{"Retry-After":"0"}}):meta())).json();
 assert.equal(first.discovery.status,"found");assert.equal(hits,2);
 const other=await(await send(env,{...defaultJob,id:"later"},()=>{hits++;return new Response("",{status:429,headers:{"Retry-After":"60"}});})).json();
 assert.equal(other.discovery.status,"unavailable");assert.equal(hits,3);
});

test('each industry notebook keeps its public research subject in both languages',()=>{
  const fixtures=[
    ['研究把冷凝余热用于预热洗水','哪些公开资料说明可用温度、流量和同期热水需求应怎样核对？','industrial waste heat recovery refrigeration'],
    ['Study heat recovery for wash-water preheating','Which sources explain how to check temperature, flow and coincident demand?','industrial waste heat recovery refrigeration'],
    ['调整灌溉时间','如何核对取水、回流水和作物用水？','irrigation return flow water withdrawals'],
    ['Irrigation scheduling','How are withdrawals and return flows distinguished?','irrigation return flow water withdrawals'],
    ['按溶氧读数调整曝气时段','怎样核对用电和鱼类需要的溶氧？','fish pond aeration dissolved oxygen'],
    ['Study aeration schedules','Which records demonstrate adequate dissolved oxygen?','fish pond aeration dissolved oxygen'],
    ['调整木材集运路线','怎样比较采运机械油耗以及临近溪流的径流风险？','forest harvesting machinery fuel consumption'],
    ['Study alternative timber extraction routes','How can diesel use and stream runoff risks be assessed?','forest harvesting machinery fuel consumption']
  ];
  for(const [change,question,words] of fixtures){
    assert.equal(selectTopic({change,question,service:''}).words,words);
    assert.notEqual(selectTopic({change,question:'Verify evidence: '+question,service:''}).words,words);
  }
});

test('reservoir storage questions keep their regional scope across discovery and verification',()=>{
 for(const question of ['怎样独立复核区域蓄水情景？','区域蓄水如何平衡灌溉、防洪空库容和供水可靠性？','How should reservoir storage meet water supply and flood needs?']){
   const job={...defaultJob,question};
   assert.equal(selectTopic(job).words,'reservoir storage reliability drought flood');
   assert.equal(selectTopic({...job,question:'Verify evidence: '+question}).words,'reservoir storage reliability streamflow drought sequences');
 }
});
test('paid plan with an empty screened source list releases its hold without a model call',async()=>{
 const result=await (await send(configured(),modelJob,async url=>{
   assert.equal(new URL(url).hostname,'api.crossref.org');
   return Response.json({status:'ok',message:{items:[]}});
 })).json();
 assert.equal(result.model.status,'skipped_no_candidates');
 assert.equal(result.billing.held_micro_usd,0);
 assert.equal(result.billing.estimated_micro_usd,0);
});
