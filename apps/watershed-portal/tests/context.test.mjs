import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {runInNewContext} from 'node:vm';
import {createRequire} from 'node:module';
const {matchWeather, lookupWeather, TOWNS} = createRequire(import.meta.url)('../shared/context.js');

test('two real town snapshots cover a common 31-day local window, including zero rain', () => {
  const dates = Array.from({length: 31}, (_, index) => '2025-01-' + String(index + 1).padStart(2, '0'));
  const cooma = matchWeather('cooma', dates);
  const tumut = matchWeather('tumut', dates);
  assert.equal(cooma.matchedCount, 31);
  assert.equal(tumut.matchedCount, 31);
  assert.deepEqual([cooma.rows[0].tempC, cooma.rows[0].rainMm], [19.3, 1.3]);
  assert.deepEqual([tumut.rows[0].tempC, tumut.rows[0].rainMm], [23.3, 0]);
  assert.equal(cooma.source.gridLat, -36.25);
  assert.equal(tumut.source.gridLon, 148.25);
  assert.equal(cooma.source.timeZone, 'Australia/Sydney');
  assert.match(cooma.source.archiveUrl, /models=era5/);
  assert.match(cooma.source.snapshotSha256, /^[\da-f]{64}$/);
});

test('one row per requested day, no cross-town or adjacent-date imputation', () => {
  const r = matchWeather('cooma', ['2025-01-01','2025-01-01','2025-02-29','2025-12-01']);
  assert.equal(r.matchedCount, 1);
  assert.equal(r.rows.length, 3);
  assert.ok(r.rows.slice(1).every(row => !row.matched && row.rainMm === null));
  for (const id of ['unknown','constructor']) assert.equal(matchWeather(id,['2025-01-01']).missingCount, 1);
  assert.equal(matchWeather('cooma', []).matchedCount, 0);
  assert.match(TOWNS.tumut.mapUrl, /query=Tumut/);
});

test('browser global loads without network or Node', async () => {
  const window = {};
  runInNewContext(await readFile(new URL('../shared/context.js', import.meta.url), 'utf8'), {window});
  assert.equal(window.WatershedContext.matchWeather('cooma', ['2025-01-01']).matchedCount, 1);
});

test('lookup sends fixed public coordinates and the date span only', async () => {
  let requested;
  const result = await lookupWeather('cooma',['2024-06-03','2024-06-01'],{nonCommercial:true,
    fetcher: async (url, init) => {
      requested = new URL(url);
      assert.equal(init.credentials, 'omit');
      assert.equal(init.referrerPolicy, 'no-referrer');
      return {ok:true,json:async()=>({timezone:'Australia/Sydney',latitude:-36.25,longitude:149.25,
        daily_units:{temperature_2m_mean:'°C',precipitation_sum:'mm'},
        daily:{time:['2024-06-01','2024-06-02','2024-06-03'],temperature_2m_mean:[4.5,3.7,5],precipitation_sum:[0,2,null]}})};
    }});
  assert.equal(requested.host,'archive-api.open-meteo.com');
  assert.equal(requested.searchParams.get('start_date'),'2024-06-01');
  assert.equal(requested.searchParams.get('end_date'),'2024-06-03');
  assert.equal(result.status,'partial');
  assert.equal(result.rows.length,2);
  assert.equal(result.rows[0].rainMm,0);
  assert.equal(result.rows[1].tempC,null);
});

test('research-use opt-in, date validation and 366-day range block fetches', async () => {
  let calls = 0;
  const fetcher = async () => { calls++; throw new Error('unexpected'); };
  for (const dates of [['2024-01-01','2025-01-01'],['2025-02-29'],[]]) {
    assert.equal((await lookupWeather('cooma',dates,{nonCommercial:true,fetcher})).status,'invalid-range');
  }
  assert.equal((await lookupWeather('cooma',['2025-01-01'],{fetcher})).status,'research-only');
  assert.equal(calls,0);
});

test('failed request leaves available local days visible and unknowns missing', async () => {
  const result = await lookupWeather('tumut',['2025-01-03','2025-02-04'],{
    nonCommercial:true,fetcher:async()=>{throw new Error('offline');}
  });
  assert.equal(result.status,'offline-fallback');
  assert.equal(result.matchedCount,1);
  assert.equal(result.rows[1].rainMm,null);
});
