'use strict';
// Requires already-installed Playwright + Chromium. This script installs nothing.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto'),{pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
const dir=__dirname,output=process.env.CLIMATEOS_SCREENSHOTS||path.join(dir,'evidence','screenshots');
fs.mkdirSync(output,{recursive:true});
(async()=>{
 const started=new Date().toISOString(),clock=performance.now(),cpu=process.cpuUsage();
 const browser=await chromium.launch({headless:true,...(process.env.CLIMATEOS_CHROMIUM?{executablePath:process.env.CLIMATEOS_CHROMIUM}:{})});
 const records=[],network=[],errors=[];
 try{
  for(const viewport of [{width:1440,height:1100},{width:390,height:844}]){
   const context=await browser.newContext({viewport,offline:true,acceptDownloads:true});
   await context.route(/^https?:/,route=>{network.push(route.request().url());return route.abort();});
   const page=await context.newPage();page.on('pageerror',e=>errors.push(e.message));
   await page.goto(pathToFileURL(path.join(dir,'prototype.html')).href);
   await page.waitForFunction(()=>window.relationshipPrototype?.getResult());
   const check=async(name,fn)=>{await fn();records.push({viewport,name,status:'PASS'});};
   await check('Initial rendered default query:68 matches',async()=>{assert.equal(await page.locator('#rx-result').getAttribute('data-status'),'DESCRIPTIVE_ONLY');assert.equal(await page.evaluate(()=>relationshipPrototype.getResult().matched.n),68);});
   await check('Original four-site map and six layers still work',async()=>{assert.equal(await page.locator('#cards article').count(),4);await page.locator('[data-layer="rain"]').click();assert.match(await page.locator('#scale').innerText(),/降水/);});
   await check('Shared calendar cursor updates extension',async()=>{await page.locator('#day').fill('0');await page.locator('#day').dispatchEvent('input');assert.match(await page.locator('#rx-map-link').innerText(),/2026-09-09/);});
   await check('Map selection does not substitute locations',async()=>{await page.locator('[data-map="batlow"]').click();assert.match(await page.locator('#batlow').getAttribute('class'),/is-selected/);});
   await check('Founder90d actual interaction returns not identifiable',async()=>{await page.locator('#rx-example').click();assert.equal(await page.locator('#rx-result').getAttribute('data-status'),'NOT_IDENTIFIABLE');assert.match(await page.locator('#rx-result').innerText(),/90 日/);});
   await check('Unknown surveyed-site elevation blocked',async()=>{await page.locator('#rx-lag').selectOption('7');await page.locator('#rx-elevationKind').selectOption('measured_site');await page.locator('#rx-run').click();assert.equal(await page.evaluate(()=>relationshipPrototype.getResult().reason),'REQUESTED_ELEVATION_SUPPORT_UNKNOWN');});
   await check('Empty match via actual controls',async()=>{await page.locator('#rx-reset').click();await page.locator('#rx-temperature').fill('55');await page.locator('#rx-tolerance').fill('0');await page.locator('#rx-run').click();assert.equal(await page.locator('#rx-result').getAttribute('data-status'),'EMPTY_MATCHES');});
   await check('Response/unit change and site grouping',async()=>{await page.locator('#rx-reset').click();await page.locator('#rx-response').selectOption('vpd');await page.locator('#rx-grouping').selectOption('site');await page.locator('#rx-run').click();assert.equal(await page.evaluate(()=>relationshipPrototype.getResult().unit),'kPa');assert.equal(await page.locator('#rx-table tbody tr').count(),4);});
   await check('Download preserves actual per-pair provenance',async()=>{const got=page.waitForEvent('download');await page.locator('#rx-export').click();const dl=await got;const dest=path.join(output,`export-${viewport.width}.json`);await dl.saveAs(dest);const json=JSON.parse(fs.readFileSync(dest,'utf8'));assert.equal(json.source_type,'reanalysis');assert.equal(json.rows.length,json.eligible);assert.equal(json.matched.n,68);});
   await check('Validation tab stays blocked',async()=>{await page.locator('#rx-validate-tab').click();assert.equal(await page.locator('#rx-validation').isVisible(),true);assert.match(await page.locator('#rx-validation').innerText(),/VALIDATION_BLOCKED/);assert.equal(await page.locator('#rx-exploration').isVisible(),false);await page.locator('#rx-explore-tab').click();});
   await check('Metadata-only and source labels visible in catalog',async()=>{await page.locator('#rx-catalog > summary').click();assert.match(await page.locator('#rx-assets').innerText(),/metadata-only/);assert.match(await page.locator('#rx-assets').innerText(),/forecast/);await page.locator('#rx-theme').selectOption('soil');assert.match(await page.locator('#rx-assets').innerText(),/C1/);await page.locator('#rx-catalog > summary').click();});
   await check('No external requests or JavaScript errors',async()=>{assert.deepEqual(network,[]);assert.deepEqual(errors,[]);assert.equal(await page.locator('#check-live').isVisible(),false);});
   await check('Responsive document has no horizontal overflow',async()=>{assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));});
   await page.locator('#rx-reset').click();await page.locator('#explorer').scrollIntoViewIfNeeded();
   await page.screenshot({path:path.join(output,`explorer-${viewport.width}.png`),fullPage:true});
   await check('Session cap enforced after20 attempts',async()=>{while(await page.evaluate(()=>relationshipPrototype.getAttempts())<20)await page.locator('#rx-run').click();const before=await page.evaluate(()=>JSON.stringify(relationshipPrototype.getResult()));await page.locator('#rx-run').click();assert.equal(await page.evaluate(()=>relationshipPrototype.getAttempts()),20);assert.equal(await page.evaluate(()=>JSON.stringify(relationshipPrototype.getResult())),before);assert.match(await page.locator('#rx-budget').innerText(),/上限/);});
   await context.close();
  }
  const report={status:'PASS',started_utc:started,elapsed_ms:performance.now()-clock,runner_CPU_ms:Object.values(process.cpuUsage(cpu)).reduce((a,b)=>a+b,0)/1000,runner_rss_bytes:process.memoryUsage().rss,browser_child_CPU:'NOT_METERED',compiled_sha256:crypto.createHash('sha256').update(fs.readFileSync(path.join(dir,'prototype.html'))).digest('hex'),browser:await browser.version(),mode:'headless Chromium, file://, offline true',checks:records.length,records,external_requests:network,errors};
  fs.writeFileSync(path.join(dir,'evidence/browser_tests.json'),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));
 }finally{await browser.close();}
})().catch(e=>{console.error(e.stack);process.exitCode=1;});
