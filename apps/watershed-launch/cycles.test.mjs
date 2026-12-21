import test from "node:test";
import assert from "node:assert/strict";
import { cycleApi } from "./cycles.mjs";
import { api as engine } from "./engine.mjs";
import { DatabaseSync } from "node:sqlite";
import { readFileSync } from "node:fs";

const base = "https://watershed.example";
const input = {
  id:"home-cycle-one", language:"en", mode:"public", site:"Valley learning plot",
  change:"Reduce pump hours", service:"Same crop and season", question:"What changes in return flow?"
};
const req = (path, data, extra = {}) => new Request(base + path, data ? {
  method:"POST", headers:{"Content-Type":"application/json", ...extra}, body:JSON.stringify(data)
} : {});
const candidate = { DOI:"10.1234/demo", title:["Gauging streamflow and sediment below irrigated land: quality assurance for citizen science water monitoring <script>hello</script>![](https://bad.invalid/pixel)"], published:{"date-parts":[[2021]]} };
function setup(fetcher = async (url) => Response.json({status:"ok",message:new URL(url).pathname.startsWith("/works/") ? candidate : {items:[candidate]}})) {
  const db = new DatabaseSync(":memory:");
  db.exec(readFileSync(new URL("schema.sql",import.meta.url),"utf8"));
  const DB = {prepare(sql) {
    const st = db.prepare(sql);
    function bound(args) {
      return {bind:(...params)=>bound(params), first:async()=>st.get(...args), all:async()=>({results:st.all(...args)}),
        run:async()=>({meta:{changes:Number(st.run(...args).changes)}})};
    }
    return bound([]);
  }};
  let fetches = 0;
  const delegate = (request, env) => engine(request, env, (url,options) => {fetches++; return fetcher(url,options);});
  return {go:(request,env={})=>cycleApi(request,{DB,...env},delegate), get count(){return fetches;}, db};
}

test("source-led second query differs; preserves service; exact replay and export add no lookup", async () => {
  const lab = setup();
  const post = () => lab.go(req("/api/cycles", input));
  const initial = await post();
  assert.equal(initial.status,201);
  const cycle = await initial.json();
  assert.equal(cycle.stop_reason,"two_round_limit");
  assert.equal(cycle.followup.site.service, input.service);
  assert.equal(cycle.followup.proposal.change,input.change);
  assert.equal(cycle.followup.mode,"public");
  assert.equal(cycle.followup.contribution.parent_id,input.id);
  assert.equal(cycle.followup.discovery.source_check.status,"record_matched");
  assert.match(cycle.followup.proposal.question,/10\.1234\/demo/);
  assert.notEqual(cycle.followup.discovery.query, cycle.first.discovery.query);
  assert.equal(lab.count,3);
  const replay = await (await post()).json();
  assert.deepEqual(replay, cycle);
  assert.equal(lab.count,3);
  const article = await lab.go(req(cycle.article_url));
  assert.match(article.headers.get("content-disposition"), /attachment/);
  const text = await article.text();
  assert.match(text,/draft: true/);
  assert.match(text,/https:\/\/doi.org\/10\.1234\/demo/);
  assert.match(text,/Parent receipt/);
  assert.match(text,/Missing evidence/);
  assert.doesNotMatch(text,/<script|!\[\]|https:\/\/bad/);
  assert.equal(lab.count,3);
  const changed = await lab.go(req("/api/cycles",{...input,site:"different"}));
  assert.equal(changed.status,409);
  assert.equal(lab.count,3);
});

test("an empty or interrupted primary lookup does not invent a second phase", async () => {
  for (const [response,reason] of [[Response.json({status:"ok",message:{items:[]}}),"no_candidate_sources"],[new Response("",{status:503}),"first_incomplete"]]) {
    const lab = setup(async()=>response.clone());
    const cycle = await (await lab.go(req("/api/cycles", input))).json();
    assert.equal(cycle.stop_reason,reason);
    assert.equal(cycle.followup,null);
    assert.equal(lab.count,1);
    await (await lab.go(req(cycle.article_url))).text();
    assert.equal(lab.count,1);
  }
});
test("interrupted follow-up leaves a readable first result and idempotent recovery", async () => {
  const lab = setup();
  const first = await (await lab.go(req("/api/runs",input))).json();
  assert.equal(lab.count,1);
  const cycle = await (await lab.go(req("/api/cycles",input))).json();
  assert.deepEqual(first,cycle.first);
  assert.equal(lab.count,3);
  const article = await (await lab.go(req(cycle.article_url))).text();
  assert.match(article,/Automatic follow-up/);
  assert.equal(lab.count,3);
});
test("empty follow-up explicitly stops; unsafe origin and disabled model do not search", async () => {
  let j=0;
  const lab = setup(async(url)=>Response.json({status:"ok",message:new URL(url).pathname.startsWith("/works/") ? candidate : {items:j++===0?[candidate]:[]}}));
  assert.equal((await lab.go(req("/api/cycles",input,{Origin:"https://elsewhere.example"}))).status,403);
  assert.equal((await lab.go(req("/api/cycles",{...input,mode:"model"}))).status,409);
  assert.equal(lab.count,0);
  const cycle = await (await lab.go(req("/api/cycles",input))).json();
  assert.equal(cycle.stop_reason,"followup_no_candidates");
  assert.equal(lab.count,3);
});
test("operator text stays inert, including attempted front matter and Markdown links",async()=>{
  const lab=setup();
  const first=await (await lab.go(req("/api/runs",{...input,id:"safe",site:'<img src="x">[bad](javascript:alert(1))'}))).json();
  const page=await (await lab.go(req("/api/runs/"+first.id+"/article.md"))).text();
  assert.doesNotMatch(page,/<img|javascript:|\[bad\]\(/);
});
test("a successful model question informs the follow-up without control over its mode or URL", async()=>{
  const lab=setup();
  const primary=await (await lab.go(req("/api/runs",input))).json();
  const modelFirst={...primary,mode:"model",model:{status:"suggestion_only",next_question:"How would sediment sampling address seasonal confounding?"}};
  const router=async(r,e)=>{
    if(r.method==="POST" && (await r.clone().json()).id === input.id) return Response.json(modelFirst);
    return lab.go(r,e);
  };
  const data=await (await cycleApi(req("/api/cycles",{...input,mode:"model"}),{},router)).json();
  assert.equal(data.followup.mode,"public");
  assert.match(data.followup.proposal.question,/sediment sampling/);
  assert.match(data.followup.discovery.query,/sediment/i);
  assert.equal(lab.count,3);
});
test("a completed model decision that no DOI fits ends the cycle",async()=>{
  const lab=setup();
  const first=await (await lab.go(req("/api/runs",input))).json();
  const router=async()=>Response.json({...first,model:{status:"suggestion_only",next_question:"Which flow series exists?",candidate_doi:null}});
  const outcome=await (await cycleApi(req("/api/cycles",input),{},router)).json();
  assert.equal(outcome.stop_reason,"model_found_no_relevant_source");
  assert.equal(outcome.followup,null);
  assert.equal(lab.count,1);
});
test("failed exact DOI lookup preserves the second result as unverified",async()=>{
  const lab=setup(async(url)=>new URL(url).pathname.startsWith("/works/") ? new Response("",{status:429,headers:{"Retry-After":"60"}})
    : Response.json({status:"ok",message:{items:[candidate]}}));
  const outcome=await (await lab.go(req("/api/cycles",input))).json();
  assert.equal(outcome.stop_reason,"followup_source_unverified");
  assert.equal(outcome.followup.discovery.source_check.http_status,429);
  assert.equal(lab.count,3);
});
