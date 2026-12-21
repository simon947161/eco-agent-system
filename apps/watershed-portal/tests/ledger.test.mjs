import assert from 'node:assert/strict';
import test from 'node:test';
import fs from 'node:fs';
import vm from 'node:vm';

const code = fs.readFileSync(new URL('../shared/ledger.js',import.meta.url),'utf8');
const sandbox = vm.createContext({});
vm.runInContext(code,sandbox);
const {sectors,estimate,parseCSV,sampleCSV}=sandbox.WatershedLedger;
const csv=(body,options={})=>parseCSV('datetime,value,unit,meter\n'+body,options);
test('industry planning estimates use units and whole counts; zero is a valid input',()=>{
  for (const [key,quantity,cost] of [['factory',39600,11088],['farm',3200,1920],['fishery',4800,null],['forest',16500,31350]]) {
    const fields=Object.fromEntries(sectors[key].fields.map(f=>[f.key,f.example]));
    const out=estimate(key,fields);
    assert.equal(out.quantity,quantity);
    if(cost===null) assert.equal(out.costAUD,null); else assert.ok(Math.abs(out.costAUD-cost)<1e-8);
    fields[sectors[key].fields[0].key]=0;
    assert.equal(estimate(key,fields).quantity,0);
  }
  const unpriced = estimate('farm',{perEvent:100,events:40,price:''});
  assert.equal(unpriced.quantity,4000);
  assert.equal(unpriced.costAUD,null);
  assert.equal(estimate('farm',{perEvent:100,events:40,price:0}).costAUD,0);
  assert.throws(()=>estimate('farm',{perEvent:100,events:40,price:'no tariff'}));
  for(const bad of [null, '', '  ', '0x65', -1, Infinity, NaN, true]) assert.throws(()=>estimate('factory',{perShift:bad,shifts:20,price:0}));
  assert.throws(()=>estimate('fishery',{power:3,hours:25,days:200}));
  assert.throws(()=>estimate('factory',{perShift:1,shifts:1.5,price:0.1}));
});
test('all templates round-trip in both modes and carry weather match dates',()=>{
  for (const key of Object.keys(sectors)) for(const mode of ['increment','cumulative']) {
    const out=parseCSV('\uFEFF'+sampleCSV(key,mode).replaceAll('\n','\r\n'),{mode,expectedUnit:sectors[key].unit});
    assert.equal(out.quantity,mode==='increment'?55:35);
    assert.equal(out.records,3);
    assert.equal(out.issues.length,0);
    assert.equal(out.dates[0],'2025-01-01');
    assert.equal(out.observedOnly,true);
  }
});
test('cumulative series sort and quarantine reset, gaps, conflicting and missing reads',()=>{
  const rows=['2025-01-03,20','2025-01-01,10','2025-01-02,15','2025-01-02,15','2025-01-04,8','2025-01-07,20','2025-01-08,23','2025-01-08,24','2025-01-09,22','2025-01-10,','2025-01-11,23','2025-01-12,25'];
  const out=csv(rows.map(s=>s+',m³,A').join('\n'),{mode:'cumulative',expectedIntervalMinutes:1440});
  assert.equal(out.quantity,12);
  assert.equal(out.resets,1);
  assert.equal(out.gaps,1);
  assert.equal(out.duplicates,1);
  assert.equal(out.acceptedIntervals,3);
  assert.ok(out.issues.some(i=>i.code==='conflict'));
  assert.ok(out.issues.some(i=>i.code==='invalid'));
});
test('single cumulative point returns unknown and separate meters never sum',()=>{
  assert.equal(csv('2025-01-01,0,L,A',{mode:'cumulative'}).quantity,null);
  assert.equal(csv('2025-01-01,0,L,A').quantity,0);
  const out=csv('2025-01-01,30,L,A\n2025-01-02,35,L,A\n2025-01-01,12,L,B\n2025-01-02,17,L,B',{mode:'cumulative'});
  assert.equal(out.quantity,null);
  assert.equal(out.totalsByMeter[0].quantity,5);
  assert.equal(out.totalsByMeter[1].quantity,5);
});
test('timezone instants deduplicate and map to Sydney dates; repeated DST hours remain distinct',()=>{
  const out=csv('2025-01-01T14:05Z,5,kWh,A\n2025-01-02T01:05+11:00,5,kWh,A');
  assert.equal(out.quantity,5);
  assert.equal(out.duplicates,1);
  assert.equal(out.dates[0],'2025-01-02');
  const dst=csv('2025-04-06T02:30+11:00,3,kWh,A\n2025-04-06T02:30+10:00,4,kWh,A');
  assert.equal(dst.quantity,7);
});
test('malformed CSV, mixed resources and ambiguous time cannot yield totals',()=>{
  for(const line of ['2025-02-30,5,L,A','2025-01-01T12:00,5,L,A','2025-01-01T12:00+14:30,5,L,A','2025-01-01,5,kW,A','2025-01-01,5,__proto__,A','2025-01-01,-1,L,A','2025-01-01,5,L,','2025-01-01,5,L,A\n2025-01-02,5,m3,A','2025-01-01,5,L,A\n2025-01-02T12:00Z,5,L,A','2025-01-01,5,L','"2025-01-01,5,L,A']) assert.throws(()=>csv(line));
  assert.throws(()=>parseCSV('datetime,value,value\n2025-01-01,3,1'));
  assert.equal(parseCSV('日期,用量,单位\n"2025-01-01","3","m³"').quantity,3);
});
