import assert from 'node:assert/strict';
import {test} from 'node:test';
import lib from '../shared/commons.js';
const {planStorage,contributionDraft,sample}=lib;

test('dry sequence and real opening use distinct calculations; water closes each month',()=>{
  const r=planStorage(sample);
  assert.equal(r.minimumOpening,17);
  assert.deepEqual(r.trajectory.map(x=>x.close),[11,4,0]);
  assert.deepEqual(r.dry,{start:0,end:2,amount:14});
  assert.equal(r.totalUnmet,2);assert.equal(r.closingGap,3);
  for(const m of r.trajectory)assert.equal(m.start-m.netNeed+m.unmet-m.surplus,m.close);
  const adequate=planStorage({...sample,opening:r.minimumOpening});
  assert.equal(adequate.totalUnmet,0);assert.equal(adequate.close,3);
});

test('a wet opening month cannot carry more than usable capacity into a later drought',()=>{
  const months=[{inflow:120,demand:0,environment:0,loss:0},{inflow:0,demand:12,environment:0,loss:0},{inflow:0,demand:10,environment:0,loss:0}];
  const r=planStorage({...sample,opening:0,reserve:0,months});
  assert.equal(r.minimumOpening,null);assert.equal(r.constrainedMonth,1);
  assert.deepEqual(r.requiredByMonth,[0,22,10]);assert.equal(r.totalSurplus,99);assert.equal(r.totalUnmet,1);
  const enough=planStorage({...sample,opening:0,headroom:3,reserve:0,months});
  assert.equal(enough.minimumOpening,0);assert.equal(enough.totalUnmet,0);
});

test('zero volumes are valid and invalid or incomplete scenarios are rejected',()=>{
  const zero=planStorage({capacity:0,headroom:0,opening:0,reserve:0,months:sample.months.map(()=>({inflow:0,demand:0,environment:0,loss:0}))});
  assert.equal(zero.minimumOpening,0);assert.equal(zero.dry.start,null);
  for(const bad of [{opening:''},{headroom:-1},{opening:22},{reserve:22},{capacity:1},{opening:Infinity},{months:[]},{months:[{}, {}, {}]}])assert.throws(()=>planStorage({...sample,...bad}));
});

test('public contribution preview needs separate source, method and a known sector',()=>{
  const fields={kind:'replicate',scope:'farm',claim:'Compare flows',source:'Public report, CC BY',method:'Same summer services, units ML'};
  const d=contributionDraft(fields,true);
  assert.match(d.title,/Independent calculation/);assert.match(d.body,/CC BY/);
  for(const edit of [{scope:'address'},{source:''},{method:' '},{claim:'x'.repeat(601)}])assert.throws(()=>contributionDraft({...fields,...edit}));
});
