import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {buildFeed,renderUpdates} from '../feedback/build-feed.mjs';

test('subscribers receive stable item IDs on repeated builds and valid escaped markup', async ()=>{
  const items=JSON.parse(await readFile(new URL('../feedback/public-updates.json',import.meta.url),'utf8'));
  const xml=buildFeed(items);
  assert.equal(buildFeed(items),xml);
  const page=renderUpdates(items);
  assert.match(page,/Two rounds of reservoir research/);
  assert.match(page,/完成两轮资料检索/);
  assert.match(page,/storage-research-receipt.json/);
  assert.equal((xml.match(/<entry>/g)||[]).length,items.length);
  assert.throws(()=>buildFeed([...items,items[0]]));
  assert.match(buildFeed([{...items[0],title:'Water & land <study>'}]),/Water &amp; land &lt;study&gt;/);
  const refs=JSON.parse(await readFile(new URL('../feedback/blowering-storage.json',import.meta.url),'utf8'));
  assert.equal(refs.records.find(x=>x.quantity==='observed_storage_approximate').observed_on,'2025-05-14');
  assert.equal(refs.comparison.period_specific_storage_target_ML,null);
});
