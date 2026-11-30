import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const {search,check,snapshot,screen,save,listSaved,sectors}=createRequire(import.meta.url)('../shared/public-research.js');

function published(doi,title,year=2020) {
  return {DOI:doi,title:[title],published:{'date-parts':[[year]]},type:'journal-article',publisher:'Example'};
}
const paper=published('10.1234/TEST','Industrial waste heat recovery for a refrigeration system');
const reply=message=>Response.json({status:'ok',message});
const denied=async()=>new Response(null,{status:429});
const netFailure=async()=>{throw TypeError('network')};
test('fixed title search filters unrelated, malformed and duplicate records; all external data is allowlisted',async()=>{
  const network=[];
  const found=await search('factory',{
    site:'Private Ltd',privateQuestion:'Which of my workers handles the source?',ledger:'secret',
    fetcher:async(url,options)=>{
      network.push({url,options});
      return reply({items:[paper,{...paper,DOI:'10.4321/2'},published('10.1234/3','Pond water supply'),
        published('invalid','Waste heat recovery'),published('10.1234/4','Increased industrial heat recovery')]});
    }
  });
  assert.equal(found.status,'live');
  assert.deepEqual(found.screening,{examined:5,excluded:2,duplicates:1,qualified:2,shown:2});
  assert.equal(found.candidates[0].doi,'10.1234/test');
  assert.equal(network.length,1);
  const {url,options}=network[0];const query=new URL(url);
  assert.equal(query.origin,'https://api.crossref.org');
  assert.equal(query.searchParams.get('query.title'),'industrial waste heat recovery refrigeration');
  assert.deepEqual([...query.searchParams.keys()].sort(),['query.title','rows','select']);
  assert.equal(options.credentials,'omit');assert.equal(options.referrerPolicy,'no-referrer');assert.equal(options.body,undefined);
  assert.deepEqual(Object.keys(options.headers),['Accept']);
  const detail=await check(found,'10.1234/test',{fetcher:async(u,o)=>{
    assert.equal(u,'https://api.crossref.org/works/10.1234%2Ftest');assert.equal(o.credentials,'omit');return reply(paper);
  }});
  assert.equal(detail.status,'live');assert.equal(detail.year,2020);assert.equal(detail.searchStatus,'live');
  assert.ok(detail.gap.en&&detail.gap.zh&&detail.rights);
  assert.equal(detail.source,'https://api.crossref.org/works/10.1234%2Ftest');
});
test('only DOIs actually returned by a search may be transmitted, even if caller changes displayed candidates',async()=>{
  let sent=0;
  const options={fetcher:()=>{sent++;return reply(paper);}};
  await assert.rejects(search('address-private',options),/unknown_public_topic/);
  const row=snapshot('farm');
  row.candidates.push({doi:'10.1234/private-address'});
  await assert.rejects(check(row,'10.1234/private-address',options),/not_a_candidate/);
  await assert.rejects(check({...row},row.candidates[0].doi,options),/not_a_candidate/);
  assert.equal(sent,0);
});
test('all sectors retain authentic basic metadata with source URL, ISO fetch time, gaps and policy',async()=>{
  assert.deepEqual(sectors,['factory','farm','fishery','forest']);
  for (const sector of sectors){
    const s=await search(sector,{fetcher:denied});
    assert.equal(s.status,'snapshot');assert.equal(s.reason,'HTTP 429');
    const c=s.candidates[0];
    assert.ok(c.doi.startsWith('10.'));assert.ok(Date.parse(s.retrievedAt));
    const screened=screen(sector,[published(c.doi,c.title,c.year)]);
    assert.equal(screened.candidates[0].doi,c.doi);
    const detail=await check(s,c.doi,{fetcher:netFailure});
    assert.equal(detail.status,'snapshot');assert.equal(detail.retrievedAt,s.retrievedAt);
    assert.ok(detail.title&&detail.publisher&&detail.gap.en&&detail.gap.zh);assert.ok(!('abstract' in detail));
  }
});
test('empty valid query stays empty; wrong DOI, missing metadata and failed verification are distinct',async()=>{
  assert.equal((await search('fishery',{fetcher:async()=>reply({items:[]})})).status,'empty');
  assert.equal((await search('fishery',{fetcher:async()=>reply({noitems:[]})})).status,'snapshot');
  const s=await search('factory',{fetcher:async()=>reply({items:[paper]})});
  const doi=s.candidates[0].doi;
  assert.equal((await check(s,doi,{fetcher:async()=>reply({...paper,DOI:'10.1234/b'})})).status,'mismatch');
  assert.equal((await check(s,doi,{fetcher:denied})).status,'unavailable');
});
test('cancelled search and DOI requests do not expose a fallback success',async()=>{
  const ctl=new AbortController();
  const wait=async(_url,o)=>new Promise((_r,reject)=>o.signal.addEventListener('abort',()=>reject(Error('abort')),{once:true}));
  const pending=search('factory',{fetcher:wait,signal:ctl.signal});ctl.abort();
  assert.deepEqual(await pending,{status:'cancelled'});
  const s=snapshot('factory');
  assert.deepEqual(await check(s,s.candidates[0].doi,{fetcher:denied,signal:ctl.signal}),{status:'cancelled'});
});
test('local notes survive re-read, repeated save updates, malformed stores are not silently overwritten',async()=>{
  const values=new Map(),storage={getItem:k=>values.get(k),setItem:(k,v)=>values.set(k,v)};
  const s=snapshot('forest');const record=await check(s,s.candidates[0].doi,{fetcher:denied});
  save(storage,record);save(storage,record);assert.deepEqual(listSaved(storage),[record]);
  const key=[...values.keys()][0];values.set(key,'broken');
  assert.throws(()=>save(storage,record));assert.equal(values.get(key),'broken');
});
