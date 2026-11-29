import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
const g=require('../shared/scene.js');
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const bankOffset=([x,y])=>Math.abs(y-g.river(x))-g.half(x);
const heightAboveRiver=([x,y])=>g.elevation(x,y)-g.elevation(x,g.river(x));

function sampleRoad(points) {
  const samples=[points[0]];
  for(let i=1;i<points.length;i++){
    const [x,y]=points[i-1],dx=points[i][0]-x,dy=points[i][1]-y;
    const intervals=Math.ceil(Math.hypot(dx,dy)*2);
    for(let j=1;j<=intervals;j++)samples.push([x+dx*j/intervals,y+dy*j/intervals]);
  }
  return samples;
}

test('channel grade, bridge angle, abutments and both approach alignments share the same plane',()=>{
  const [a,b]=g.bridge, span=distance(a,b);
  const tangent=[1,g.riverSlope(g.crossing[0])];
  const dot=(b[0]-a[0])*tangent[0]+(b[1]-a[1])*tangent[1];
  assert.ok(Math.abs(dot)/span<1e-10);
  assert.ok(a[1]<g.river(a[0])-g.half(a[0])&&b[1]>g.river(b[0])+g.half(b[0]));
  for(const [end,road] of [[a,g.roads.northApproach],[b,g.roads.southApproach]]){
    assert.deepEqual(end,road[0]);
    const [dx,dy]=[road[1][0]-end[0],road[1][1]-end[1]];
    assert.ok(Math.abs(dx*tangent[0]+dy*tangent[1])<1e-10);
  }
  for(let x=-450;x<=450;x+=5)assert.ok(g.elevation(x+5,g.river(x+5))<g.elevation(x,g.river(x)));
});

test('illustrative road grade is at most 10 percent and only the bridge occupies the river',()=>{
  for(const [name,points] of Object.entries(g.roads)){
    const all=sampleRoad(points);
    assert.ok(all.every(p=>bankOffset(p)>0),name+' touches the main channel');
    for(let i=1;i<all.length;i++){
      const grade=Math.abs(g.elevation(...all[i])-g.elevation(...all[i-1]))/distance(all[i],all[i-1]);
      assert.ok(grade<=.10,name+' grade '+grade);
    }
  }
  const valley=g.roads.southRoad;
  assert.ok(valley.some(p=>distance(p,g.roads.factoryLane[0])<.01));
  assert.ok(valley.some(p=>distance(p,g.roads.fishLane[0])<.01));
  assert.ok(distance(g.roads.northApproach.at(-1),g.roads.track[0])<.01);
});

test('pond footprints, irrigated toe, dry industrial bench and distinct upland and riparian woods',()=>{
  for(const [px,py,w,d] of g.pondPools)for(let u=0;u<=w;u+=w/8)for(let v=0;v<=d;v+=d/8){
    const [a,b]=g.iso(u,v),p=[px+a,py+b];assert.ok(bankOffset(p)>9);assert.ok(heightAboveRiver(p)<4);
  }
  const anchored=(key)=>[g.villages[key].x,g.villages[key].y];
  assert.ok(heightAboveRiver(anchored('factory'))>7);
  const farm=anchored('farm');assert.ok(heightAboveRiver(farm)<5);
  assert.ok(g.elevation(farm[0],farm[1]-60)>g.elevation(...farm)+3);
  assert.ok(heightAboveRiver(anchored('forest'))>50);
  const b=g.facilities.forest.buffer,p=[g.villages.forest.x+b[0],g.villages.forest.y+b[1]];
  assert.ok(bankOffset(p)>0&&bankOffset(p)<7);assert.ok(heightAboveRiver(p)<1);
  assert.ok(g.swale.every((p,i)=>!i||g.elevation(...p)<=g.elevation(...g.swale[i-1])+.00001));
  assert.ok(bankOffset(g.swale.at(-1))<=0);
});

test('A–B samples, river reference and profile end are reproduced directly from map elevations',()=>{
  const {points,riverDistance,unit}=g.section,[a,b]=g.sectionEnds;
  assert.equal(unit,'m');assert.equal(points[0].distance,0);
  assert.equal(points.at(-1).distance,distance(a,b));
  const bed=points.find(p=>p.distance===riverDistance);assert.ok(bed);
  assert.ok(Math.abs((a[1]+riverDistance)-g.river(a[0]))<1e-8);
  for(const p of points){
    assert.equal(g.elevation(a[0],a[1]+p.distance),p.elevation);
  }
  assert.ok(points[0].elevation>bed.elevation+50);
  assert.ok(points.at(-1).elevation>bed.elevation+6);
});

test('bilingual mobile and desktop labels can be clicked in the overview and the matching four detail views',()=>{
  const source=fs.readFileSync(new URL('../shared/scene.js',import.meta.url),'utf8');
  const binding={window:{},document:{hidden:false,addEventListener(){},removeEventListener(){},createElement(){return canvasFor(1,1)}},
    ResizeObserver:class{observe(){} disconnect(){}},cancelAnimationFrame(){},
    requestAnimationFrame(){throw Error('unexpected animation with reduced motion')}};
  binding.window.matchMedia=()=>({matches:true,addEventListener(){},removeEventListener(){}});
  function canvasFor(w,h){
    const labels=[],events={};
    const ctx=new Proxy({measureText:t=>({width:[...t].length*7}),
      fillText:(t,x,y)=>labels.push({t,x,y})},{get:(o,k)=>k in o?o[k]:(()=>{})});
    return {width:w,height:h,style:{},events,labels,getContext:()=>ctx,getBoundingClientRect:()=>({left:0,top:0,width:w,height:h}),
      addEventListener:(name,fn)=>{events[name]=fn},removeEventListener:name=>{delete events[name]}};
  }
  vm.runInNewContext(source,binding);
  for(const sector of ['overview',...Object.keys(g.villages)])for(const lang of ['en','zh'])for(const [w,h] of [[320,340],[840,490]]){
    const canvas=canvasFor(w,h),selected=[];
    const api=binding.window.WatershedScene.mount(canvas,{sector,lang,onSelect:k=>selected.push(k)});
    const features=sector==='overview'?g.villages:g.facilities[sector];
    for(const [id,f] of Object.entries(features)){
      const text=sector==='overview'?f[lang]:f[lang==='en'?4:3];
      const label=canvas.labels.findLast(item=>item.t===text);
      assert.ok(label&&label.x>0&&label.x<w&&label.y>0&&label.y<h,[w,sector,text].join(' '));
      canvas.events.click({clientX:label.x+1,clientY:label.y});
      assert.equal(selected.at(-1),id);
    }
    api.setSection(true);
    if(sector==='overview')assert.ok(['A','B'].every(t=>canvas.labels.some(l=>l.t===t)));
    api.setSection(false);api.setTime(20);api.setPaused(true);api.destroy();
    assert.equal(Object.keys(canvas.events).length,0);
  }
});
