import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

test('standalone build retains sector and notebook deep links and legacy English bookmarks', async () => {
  const dest = await mkdtemp(join(tmpdir(), 'watershed-routes-'));
  const builder = fileURLToPath(new URL('../build-public.mjs', import.meta.url));
  try {
    execFileSync(process.execPath, [builder, dest]);
    const read = path => readFile(join(dest, path), 'utf8');
    for (const route of ['places/factory','places/farm','places/fishery','places/forest','notebook']) {
      const html = await read(route+'/index.html');
      assert.match(html, /src="\/portal\.js"/);
      assert.match(html, /href="\/portal\.css"/);
    }
    for (const name of ['index.html','english.html']) {
      const html = await read(name);
      const script = html.match(/<script>(.*?)<\/script>/s)[1];
      for (const hash of ['', '#records']) {
        let target = null;
        vm.runInNewContext(script, {URLSearchParams, location:{hash, search:'', replace(url){target=url;}}});
        assert.equal(target, name === 'english.html'
          ? (hash ? '/factory-atlas/english.html#records' : '/?lang=en')
          : (hash ? '/factory-atlas/#records' : null));
      }
    }
    assert.match(await read('factory-atlas/index.html'), /href="\/places\/factory\//);
    assert.match(await read('factory-atlas/english.html'), /\bid="records"/);
  } finally {
    await rm(dest, {recursive:true, force:true});
  }
});
