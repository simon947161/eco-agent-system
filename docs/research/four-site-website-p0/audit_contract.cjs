'use strict';
// Offline function tests, not a browser or a production writer. No networking.
// node audit_contract.cjs PR217_DIRECTORY LIVE_JSON PR206_VIEWER RECEIPT_JSON
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const [root,liveFile,viewerFile,outFile]=process.argv.slice(2);
if(!outFile)throw Error('Four positional paths required');
const dir=path.resolve(root),E=require(path.join(dir,'engine.js'));
const html=fs.readFileSync(path.join(dir,'prototype.html'),'utf8'),panel=fs.readFileSync(path.join(dir,'panel.js'),'utf8');
const live=JSON.parse(fs.readFileSync(liveFile,'utf8')),viewer=fs.readFileSync(viewerFile,'utf8');
const layer=JSON.parse(fs.readFileSync(path.join(dir,'layer_registry.json'),'utf8')).layers[0],clone=x=>structuredClone(x);
const records=[],start=new Date().toISOString(),clock=performance.now(),cpu=process.cpuUsage();
function test(name,fn,kind='guard'){try{fn();records.push({name,kind,status:'PASS'});}catch(e){records.push({name,kind,status:'FAIL',error:e.message});}}
const source=viewer.slice(viewer.indexOf('const sydney ='),viewer.indexOf('function showWeather'));
const update=viewer.match(/async function checkLatest\(\)\{.*?\n\}/s)[0];
function env(batch,{fault=false,fetchFailure=false}={}){
 const nodes={},ctx={Intl,Date,Number,Array,Object,Math,layout:E.SITES.map(name=>({name})),layers:Object.fromEntries(['soil','deficit','rain','wind','mslp','vpd'].map(x=>[x,{}])),location:{protocol:'https:'},data:clone(live.history),state:{day:83},end:83,liveUrl:'fixture://pinned',liveHistoryUrl:'fixture://history',AbortSignal:{timeout:()=>null},stop:()=>{},updateDates:()=>{if(fault)throw Error('injected render failure');},refresh:()=>{},showWeather:()=>{},fetch:async()=>{if(fetchFailure)throw Error('injected unavailable');return {ok:true,json:async()=>batch};},$:key=>nodes[key]??(nodes[key]={})};
 vm.createContext(ctx);vm.runInContext(source+'\n'+update+'\ncheckedAt='+Date.parse(live.checkedAt)+';',ctx);
 return {ctx,nodes,valid:h=>{ctx.candidate=h;return vm.runInContext('validHistory(candidate)',ctx);},run:()=>vm.runInContext('checkLatest()',ctx)};
}
(async()=>{
 test('Pinned complete history accepted by old viewer',()=>assert(env(live).valid(live.history)));
 for(const [name,mutate] of [['short array',h=>h.sites.Tumut.rain.pop()],['nonfinite numeric',h=>h.sites.Tumut.rain[0]=Infinity],['duplicate calendar',h=>h.dates[1]=h.dates[0]],['missing canonical site',h=>delete h.sites.Batlow]])test('Old viewer rejects '+name,()=>{let h=clone(live.history);mutate(h);assert(!env(live).valid(h));});
 for(const [name,mutate] of [['wrong coordinates',h=>h.sites.Tumut.coords=[0,0]],['extra fifth site',h=>h.sites.Gingin=clone(h.sites.Tumut)],['absent raw evidence',h=>delete h.evidence],['changed raw value retaining fingerprint',h=>h.sites.Tumut.rain[0]=999],['missing temperature condition',h=>delete h.sites.Tumut.tmax],['invented source label',h=>h.source='observation']])test('Gap reproduced: old viewer accepts '+name,()=>{let h=clone(live.history);mutate(h);assert(env(live).valid(h));},'gap_reproduction');
 const candidate=clone(live);candidate.history.receiptSha='a'.repeat(64);
 let x=env(candidate,{fault:true});await x.run();test('Gap reproduced: renderer failure leaves new data assigned',()=>assert.equal(x.ctx.data.receiptSha,candidate.history.receiptSha),'gap_reproduction');
 test('Gap reproduced: failure banner describes mutated cutoff',()=>assert.match(x.nodes['#freshness'].textContent,/暂时无法读取最新批次/),'gap_reproduction');
 x=env(candidate,{fetchFailure:true});await x.run();test('Fetch failure preserves prior data',()=>assert.equal(x.ctx.data.receiptSha,live.history.receiptSha));
 let older=clone(candidate);older.checkedAt='2026-01-01T00:00:00Z';x=env(older);await x.run();test('Older checkedAt rejected',()=>assert.equal(x.ctx.data.receiptSha,live.history.receiptSha));
 let regression=clone(candidate);regression.history.dates=regression.history.dates.map(d=>new Date(Date.parse(d)-86400000).toISOString().slice(0,10));regression.history.cutoff=regression.history.dates.at(-1);x=env(regression);await x.run();test('Cutoff regression rejected',()=>assert.equal(x.ctx.data.receiptSha,live.history.receiptSha));
 x=env(candidate);await x.run();test('Equal checkedAt with changed fingerprint is accepted',()=>assert.equal(x.ctx.data.receiptSha,candidate.history.receiptSha),'behavior');
 const run=(data=live.history,q={},l=layer)=>E.explore(data,l,q);
 test('PR217 input immutable',()=>{let d=clone(live.history),before=JSON.stringify(d);run(d);assert.equal(JSON.stringify(d),before);});
 test('Actual null temperature excludes four rows at lag0',()=>{let r=run(live.history,{lag:0});assert.equal(r.eligible,332);assert.equal(r.dropped.missing_condition,4);});
 test('90-day lag refuses unsupported window',()=>{let r=run(live.history,{lag:90});assert.equal(r.status,'NOT_IDENTIFIABLE');assert.equal(r.matched.mean,null);});
 test('Scientific validation remains blocked',()=>assert.equal(run(live.history,{track:'validation'}).status,'VALIDATION_BLOCKED'));
 for(const [name,mutate,reason] of [['wrong response unit',l=>l.variables.soilDaily.unit='m3/m3','INCOMPATIBLE_UNITS'],['10cm point depth',l=>l.variables.soilDaily.depth='point-10cm','INCOMPATIBLE_DEPTH'],['wrong daily support',l=>l.time_support='local_day','INCOMPATIBLE_TIME_SUPPORT'],['metadata-only',l=>l.source_type='metadata-only','METADATA_ONLY_OR_UNAVAILABLE'],['unknown rights',l=>l.licence.status='unknown','RIGHTS_OR_ADMISSION']])test('Panel refuses '+name,()=>{let l=clone(layer);mutate(l);assert.equal(run(live.history,{},l).reason,reason);});
 test('Response null refused per row, never zero-filled',()=>{let d=clone(live.history);d.sites.Tumut.soilDaily[7]=null;let r=run(d);assert(r.dropped.missing_response>=1);});
 test('Source label remains reanalysis',()=>assert.equal(run().source_type,'reanalysis'));
 test('Offline build disables live fetch',()=>{assert(html.includes("connect-src 'none'"));assert(!html.includes('await fetch('));});
 test('Gap: panel initialization is unconditional, default-off integration not implemented',()=>assert(panel.includes('set(E.DEFAULTS);catalogue();run();')),'gap_reproduction');
 const results=[0,7,30,90].map(lag=>{let r=run(live.history,{lag});return {lag,status:r.status,eligible:r.eligible??null,matched:r.matched,unmatched:r.unmatched,dropped:r.dropped};});
 const receipt={status:records.some(x=>x.status==='FAIL')?'FAIL':'PASS',meaning:'PASS verifies assertions, including reproduction of existing gaps; it is not staging clearance.',started_utc:start,elapsed_ms:performance.now()-clock,CPU_ms:Object.values(process.cpuUsage(cpu)).reduce((a,b)=>a+b,0)/1000,rss_bytes:process.memoryUsage().rss,runtime:process.version,source_sha256:crypto.createHash('sha256').update(viewer).digest('hex'),tests:records.length,records,results,production_restore_tested:false};
 fs.mkdirSync(path.dirname(outFile),{recursive:true});fs.writeFileSync(outFile,JSON.stringify(receipt,null,2)+'\n');console.log(JSON.stringify({status:receipt.status,tests:records.length,failures:records.filter(r=>r.status==='FAIL')}));if(receipt.status==='FAIL')process.exitCode=1;
})().catch(e=>{console.error(e);process.exitCode=1;});
