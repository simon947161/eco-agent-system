import { buildFeed, renderUpdates } from './feedback/build-feed.mjs';
import { cp, mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('.', import.meta.url));
const dest = resolve(process.argv[2] ?? join(root, 'dist'));
const assetNames = ['portal.css', 'scene.js', 'ledger.js', 'context.js', 'public-research.js', 'portal.js'];
const pageNames = ['', 'places/factory', 'places/farm', 'places/fishery', 'places/forest', 'notebook'];
const legacyAnchor = "['#atlas','#records','#about'].includes(location.hash)";
const rootRedirect = '<script>if (' + legacyAnchor + ') { const file = new URLSearchParams(location.search).get("lang") === "en" ? "english.html" : ""; location.replace("/factory-atlas/"+file+location.hash); }</script>';
const page = await readFile(join(root, 'shared/home.html'), 'utf8');
await mkdir(dest, { recursive: true });
for (const name of assetNames) await cp(join(root, 'shared', name), join(dest, name));
for (const name of pageNames) {
  await mkdir(join(dest, name), { recursive: true });
  await writeFile(join(dest, name, 'index.html'), name ? page : page.replace('</head>', rootRedirect+'</head>'));
}
await mkdir(join(dest,'commons'),{recursive:true});

for(const name of ['commons.css','commons.js']) await cp(join(root,'shared',name),join(dest,name));
await mkdir(join(dest,'data'),{recursive:true});
await cp(join(root,'feedback/blowering-storage.json'),join(dest,'data/blowering-storage.json'));
await cp(join(root,'pilot/public-source-check-2026-11-30.json'),join(dest,'data/storage-research-receipt.json'));
const updates = JSON.parse(await readFile(join(root,'feedback/public-updates.json'),'utf8'));
await writeFile(join(dest,'updates.atom'),buildFeed(updates));
const commons = await readFile(join(root,'shared/commons.html'),'utf8');
await writeFile(join(dest,'commons/index.html'),commons.replace('<!-- latest-public-updates -->',renderUpdates(updates)));
await cp(join(root, 'factory-atlas'), join(dest, 'factory-atlas'), {recursive:true});
await cp(join(root,'factory-atlas/ClimateOS-English-Shortcut.zip'), join(dest,'ClimateOS-English-Shortcut.zip'));
await writeFile(join(dest,'english.html'), '<!doctype html><html lang="en"><meta charset="utf-8"><title>ClimateOS Watershed</title><script>location.replace('+legacyAnchor+' ? "/factory-atlas/english.html"+location.hash : "/?lang=en")</script><a href="/?lang=en">Open the English watershed map</a></html>');
console.log('Built the public watershed portal in '+dest);
