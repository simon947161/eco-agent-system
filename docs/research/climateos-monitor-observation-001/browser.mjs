// Node 24 + existing Chrome. Isolated temporary browser profile, local file only.
import {spawn} from 'node:child_process';
import {readFileSync, mkdtempSync, writeFileSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {once} from 'node:events';
import {setTimeout as delay} from 'node:timers/promises';
import assert from 'node:assert/strict';
const profile=mkdtempSync(join(tmpdir(),'monitor260-'));
const edge=spawn(process.env.EDGE||'C:/Program Files/Google/Chrome/Application/chrome.exe',
 ['--headless=new','--disable-background-networking','--disable-extensions','--no-first-run',
 '--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{windowsHide:true});
let ws,seq=0;
const pending=new Map(),errors=[],network=[];
try{
 let endpoint;
 for(let i=0;i<100&&!endpoint;i++){
  await delay(100);
  try{endpoint='ws://127.0.0.1:'+parseInt(readFileSync(join(profile,'DevToolsActivePort'),'utf8'))}catch{}
 }
 assert(endpoint,'browser startup timeout');
 const tabs=await (await fetch('http://'+new URL(endpoint).host+'/json/list')).json();
 ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);
 await once(ws,'open');
 ws.onmessage=e=>{
  const {id,method,params,result,error}=JSON.parse(e.data);
  if(id){pending.get(id)(result,error);pending.delete(id)}
  if(method==='Runtime.exceptionThrown'||method==='Log.entryAdded'&&params.entry.level==='error')errors.push(params);
  if(method==='Network.requestWillBeSent'&&!params.request.url.startsWith('file:'))network.push(params.request.url);
 };
 function send(method,params={}){
  return new Promise((resolve,reject)=>{
   const id=++seq;
   pending.set(id,(r,e)=>e?reject(Error(e.message)):resolve(r));
   ws.send(JSON.stringify({id,method,params}));
  });
 }
 async function js(expression){
  const r=await send('Runtime.evaluate',{expression,returnByValue:true});
  if(r.exceptionDetails)throw Error(r.exceptionDetails.text+' '+r.result.description);
  return r.result.value;
 }
 async function click(selector){
  const point=await js(`(()=>{const b=document.querySelector('${selector}');b.scrollIntoView({block:'center'});const r=b.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()`);
  for(const type of ['mousePressed','mouseReleased'])await send('Input.dispatchMouseEvent',{type,...point,button:'left',clickCount:1});
 }
 async function check(test){
  assert.equal(await js(test),true,test);console.log('PASS',test);
 }
 async function size(width,height){
  await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:width<500});
  await delay(180);
 }
 for(const m of ['Runtime','Log','Network','Page'])await send(m+'.enable');
 await size(1440,1000);
 await send('Page.navigate',{url:pathToFileURL('index.html').href});
 await delay(700);
 console.log(await js('document.body.innerText.slice(0,350)'));
 for(const [n,w,h] of [['desktop',1440,1000],['compact',390,844]]){
  await size(w,h);
  await check("document.documentElement.scrollWidth<=innerWidth && [...document.querySelectorAll('svg text')].every(t=>t.getBoundingClientRect().right<=t.ownerSVGElement.getBoundingClientRect().right+1)");
  await check("!$('app').hidden && $('cards').children.length===4 && $('charts').children.length===2 && $('cards').children[2].innerText.includes('+0.45')");
  writeFileSync(n+'.png',Buffer.from((await send('Page.captureScreenshot')).data,'base64'));
 }
 await click('#next');
 await check("$('date').value==='2020-01' && $('proof').textContent.includes('2020-01') && $('compare').textContent.includes('2020-01')");
 await click('#prev');
 await click('#cards button');
 await check("$('rain').textContent.includes('Dinner Plain') && $('cards').children[0].innerText.includes('热旱')");
 await size(1440,1000);
 await click('#events button');
 await check("$('title').textContent.includes('Wagga Wagga · 2018-04') && $('charts').querySelectorAll('circle').length===10");
 await click('#only');await check("$('records').children.length===480");
 await click('#only');await check("$('records').children.length===37");
 await click('#records button');await check("$('coverage').textContent.includes('分类不同')");
 await click('#inspect summary');await check("$('inspect').open && $('proof').textContent.includes('cf7a7a840')");
 await js("$('source').selectedIndex=1;$('source').dispatchEvent(new Event('change'))");
 await check("$('charts').children.length===1 && !$('cards').innerText.includes('热') && $('overview').hidden && !$('proof').innerText.includes('joint')");
 await js("$('phase').selectedIndex=1;$('phase').dispatchEvent(new Event('change'))");
 await check("$('date').value==='2014-12' && $('next').disabled && $('coverage').innerText.includes('无验证资格')");
 await js("$('slider').focus()");
 await send('Input.dispatchKeyEvent',{type:'keyDown',key:'ArrowLeft',windowsVirtualKeyCode:37});
 await check("$('date').value==='2014-11'");
 await js("$('source').selectedIndex=0;$('source').dispatchEvent(new Event('change'));$('slider').value=0;$('slider').dispatchEvent(new Event('input'))");
 await check("$('date').value==='1979-01' && $('prev').disabled && $('charts').querySelectorAll('circle').length===2 && $('proof').textContent.includes('silo-history')");
 await click('#jump');await check("$('title').innerText.includes('Tumut · 2019-12') && document.body.innerText.includes('Cooma · NOT_ASSESSED')");
 assert.deepEqual(errors,[]);assert.deepEqual(network,[]);
 console.log('PASS no page network or JS/console errors');
}finally{
 if(ws?.readyState===1){ws.send(JSON.stringify({id:9999,method:'Browser.close'}));ws.onmessage=null}else edge.kill();
 await delay(500);
 try{rmSync(profile,{recursive:true,maxRetries:3})}catch{console.warn('temporary profile locked')}
}
