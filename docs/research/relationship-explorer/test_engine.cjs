'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const E=require('./engine.js'),dir=__dirname;
const html=fs.readFileSync(path.join(dir,'prototype.html'),'utf8');
const data=JSON.parse(html.match(/id="frozen">(.*?)<\/script>/s)[1]);
const layer=JSON.parse(fs.readFileSync(path.join(dir,'layer_registry.json'),'utf8')).layers[0];
const clone=x=>structuredClone(x),checks=[],testStart=new Date().toISOString(),testClock=performance.now(),testCPU=process.cpuUsage();let failures=0;
function test(name,fn){try{fn();checks.push({name,status:'PASS'});}catch(e){failures++;checks.push({name,status:'FAIL',error:e.stack});}}
function fixture(){return {dates:['2026-09-01','2026-09-08','2026-10-01'],sites:Object.fromEntries(E.SITES.map(name=>[name,{grid:{elevation:277},tmax:[20,20,null],rain:[0,2,0],soilDaily:[10,20,30],et0:[1,2,3],vpd:[0,1,2]}]))};}
function run(d=fixture(),q={},l=layer){return E.explore(d,l,q);}
test('Calendar lag uses exact date, not next row: 7d response20',()=>{const r=run();assert.equal(r.matched.n,4);assert.equal(r.matched.mean,20);assert.equal(r.dropped.no_lag_date,8);assert.deepEqual(r.matched.response_dates,['2026-09-08']);});
test('30-day calendar lag across gap: response30',()=>assert.equal(run(fixture(),{lag:30}).matched.mean,30));
test('Response at t+lag, never reversed',()=>assert.equal(run(fixture(),{lag:7}).rows[0].responseDate,'2026-09-08'));
test('Missing condition not converted to zero',()=>{const d=fixture();d.sites.Batlow.tmax[0]=null;assert.equal(run(d).matched.n,3);assert.equal(run(d).dropped.missing_condition,1);});
test('Missing response not zero-filled',()=>{const d=fixture();d.sites.Tumut.soilDaily[1]=null;assert.equal(run(d).matched.n,3);assert.equal(run(d).dropped.missing_response,1);});
test('Zero rainfall response preserved',()=>assert.equal(run(fixture(),{lag:0,response:'rain'}).matched.mean,0));
test('Missing elevation excluded and counted',()=>{const d=fixture();d.sites.Tumut.grid.elevation=null;assert.equal(run(d).matched.n,3);assert.equal(run(d).dropped.missing_elevation,1);});
test('Incompatible response units rejected',()=>{const l=clone(layer);l.variables.soilDaily.unit='m3/m3';assert.equal(run(fixture(),{},l).reason,'INCOMPATIBLE_UNITS');});
test('10cm point is not 0–100cm layer',()=>{const l=clone(layer);l.variables.soilDaily.depth='point-10cm';assert.equal(run(fixture(),{},l).reason,'INCOMPATIBLE_DEPTH');});
test('Temperature K cannot silently serve degC matching',()=>{const l=clone(layer);l.variables.tmax.unit='K';assert.equal(run(fixture(),{},l).reason,'INCOMPATIBLE_CONDITION_UNITS');});
test('Instantaneous temperature cannot serve daily max',()=>{const l=clone(layer);l.variables.tmax.temporal='instantaneous';assert.equal(run(fixture(),{},l).reason,'INCOMPATIBLE_CONDITION_SUPPORT');});
test('Local observation day cannot silently join UTC',()=>{const l=clone(layer);l.time_support='09:00_AWST';assert.equal(run(fixture(),{},l).reason,'INCOMPATIBLE_TIME_SUPPORT');});
test('External station support cannot replace model grid',()=>{const l=clone(layer);l.spatial_support='external_station';assert.equal(run(fixture(),{},l).reason,'INCOMPATIBLE_SPATIAL_SUPPORT');});
test('Metadata only source rejected',()=>{const l=clone(layer);l.source_type='metadata-only';assert.equal(run(fixture(),{},l).status,'DATA_NOT_READY');});
test('Unknown rights rejected',()=>{const l=clone(layer);l.licence.status='unknown';assert.equal(run(fixture(),{},l).reason,'RIGHTS_OR_ADMISSION');});
test('Source type explicitly retained, never promoted',()=>{for(const type of E.TYPES.filter(t=>t!=='metadata-only')){const l=clone(layer);l.source_type=type;assert.equal(run(fixture(),{},l).source_type,type);}});
test('Unknown source type rejected',()=>{const l=clone(layer);l.source_type='real';assert.equal(run(fixture(),{},l).reason,'UNKNOWN_SOURCE_TYPE');});
test('Validation remains blocked',()=>assert.equal(run(fixture(),{track:'validation'}).status,'VALIDATION_BLOCKED'));
test('Duplicate date rejected',()=>{const d=fixture();d.dates[1]=d.dates[0];assert.equal(run(d).reason,'INVALID_OR_DUPLICATE_DATE');});
test('Invalid date not normalized by Date parser',()=>{const d=fixture();d.dates[0]='2026-02-30';assert.equal(run(d).reason,'INVALID_OR_DUPLICATE_DATE');});
test('External fifth site rejected',()=>{const d=fixture();d.sites.Gingin=d.sites.Tumut;assert.equal(run(d).reason,'DATA_SHAPE_OR_BUDGET');});
test('Wrong array shape rejected',()=>{const d=fixture();d.sites.Tumut.tmax.pop();assert.equal(run(d).reason,'ARRAY_SHAPE');});
test('Unsupported lag rejected',()=>assert.equal(run(fixture(),{lag:1}).reason,'INVALID_QUERY'));
test('NaN or reversed range rejected',()=>{assert.equal(run(fixture(),{temperature:NaN}).reason,'INVALID_BOUNDS');assert.equal(run(fixture(),{rainfallMin:2,rainfallMax:1}).reason,'INVALID_BOUNDS');});
test('Inclusive temperature tolerance and rainfall bounds',()=>{const d=fixture();d.sites.Batlow.tmax[0]=22;d.sites.Batlow.rain[0]=1;assert.equal(run(d).matched.n,4);});
test('Empty match explicit; means null, not zero',()=>{const r=run(fixture(),{temperature:55,tolerance:0});assert.equal(r.status,'EMPTY_MATCHES');assert.equal(r.matched.mean,null);assert.equal(r.unmatched.n,r.baseline.n);});
test('Complement + matched = eligible; baseline includes both',()=>{const r=run(fixture(),{lag:0});assert.equal(r.matched.n,4);assert.equal(r.unmatched.n,4);assert.equal(r.baseline.n,8);assert.equal(r.baseline.mean,15);assert.equal(r.groups[0].difference,-10);});
test('Input immutability',()=>{const before=JSON.stringify(data);run(data);assert.equal(JSON.stringify(data),before);});
test('Actual84 day90 lag NOT_IDENTIFIABLE',()=>{const r=run(data,{lag:90});assert.equal(r.status,'NOT_IDENTIFIABLE');assert.equal(r.reason,'LAG_BEYOND_COVERAGE');assert.equal(r.baseline.n,0);assert.equal(r.baseline.mean,null);});
test('Surveyed-site/native-grid elevation unknown, not substituted',()=>{for(const elevationKind of ['measured_site','native_grid'])assert.equal(run(data,{elevationKind}).reason,'REQUESTED_ELEVATION_SUPPORT_UNKNOWN');});
test('Actual December1 missing tmax excludes four contemporaneous rows',()=>{const r=run(data,{lag:0});assert.equal(r.considered,336);assert.equal(r.dropped.missing_condition,4);assert.equal(r.eligible,332);});
test('Actual canonical source label remains reanalysis',()=>{const r=run(data);assert.equal(r.source_type,'reanalysis');assert.equal(r.science,'PENDING');assert.equal(r.unit,'mm');});
test('Actual overlap dates satisfy lag and source presence',()=>{for(const lag of [0,7,30])for(const r of run(data,{lag}).rows){assert.equal((Date.parse(r.responseDate)-Date.parse(r.date))/86400000,lag);assert(data.dates.includes(r.responseDate));}});
test('Layer catalogue covers all six source labels',()=>{const c=JSON.parse(fs.readFileSync(path.join(dir,'evidence_catalog.json'),'utf8'));assert.deepEqual([...new Set(c.assets.map(a=>a.source_type))].sort(),E.TYPES.slice().sort());});
const started=new Date().toISOString(),cpu=process.cpuUsage(),t0=performance.now();
const queries=[0,7,30,90].map(lag=>({name:`temperature20_plusminus2_dry_0to1mm_SON_lag${lag}`,query:{...E.DEFAULTS,lag}}));
queries.push({name:'fixed_empty_extreme',query:{...E.DEFAULTS,temperature:55,tolerance:0}});
const results=queries.map(x=>({...x,result:run(data,x.query)}));
const output={method:'Five fixed descriptive queries; no search/optimization/p values',started_utc:started,
  CPU_ms:Object.values(process.cpuUsage(cpu)).reduce((a,b)=>a+b,0)/1000,elapsed_ms:performance.now()-t0,
  source_sha256:crypto.createHash('sha256').update(fs.readFileSync(path.join(dir,'prototype.html'))).digest('hex'),results};
fs.writeFileSync(path.join(dir,'evidence/actual_results.json'),JSON.stringify(output,null,2)+'\n');
const receipt={runtime:process.version,started_utc:testStart,elapsed_ms:performance.now()-testClock,CPU_ms:Object.values(process.cpuUsage(testCPU)).reduce((a,b)=>a+b,0)/1000,rss_bytes_at_end:process.memoryUsage().rss,compiled_sha256:output.source_sha256,status:failures?'FAIL':'PASS',tests:checks.length,failures,checks};
fs.writeFileSync(path.join(dir,'evidence/engine_tests.json'),JSON.stringify(receipt,null,2)+'\n');
console.log(JSON.stringify({tests:checks.length,failures,results:results.map(x=>({name:x.name,status:x.result.status,matched:x.result.matched?.n,eligible:x.result.eligible,mean:x.result.matched?.mean}))},null,2));
if(failures) {console.error(JSON.stringify(checks.filter(x=>x.status==='FAIL')));process.exitCode=1;}
