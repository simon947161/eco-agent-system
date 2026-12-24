// Local QA only. Dedicated headless process, temporary empty profile.
const {spawn}=require('node:child_process'), fs=require('node:fs'), path=require('node:path')
const url=require('node:url').pathToFileURL(path.resolve('explorer.html')).href
const profile=fs.mkdtempSync(path.join(require('node:os').tmpdir(),'ecoqa-'))
const chrome=spawn(process.argv[2],['--headless=new','--no-first-run','--disable-background-networking','--disable-extensions','--remote-debugging-pipe','--user-data-dir='+profile,'about:blank'],{stdio:['ignore','ignore','ignore','pipe','pipe'],windowsHide:true})
let buf='',id=0,sessionId,errors=[],external=[],pending={}
chrome.stdio[4].setEncoding('utf8').on('data',chunk=>{
 buf+=chunk
 while(buf.includes('\0')){
  const k=buf.indexOf('\0'),r=JSON.parse(buf.slice(0,k));buf=buf.slice(k+1)
  if(r.id) pending[r.id](r)
  if(r.method==='Runtime.exceptionThrown'||r.method==='Log.entryAdded'&&r.params.entry.level==='error')errors.push(r.params)
  if(r.method==='Network.requestWillBeSent'&&r.params.request.url!==url)external.push(r.params.request.url)
 }
})
function send(method,params={}){
 return new Promise((ok,fail)=>{
  pending[++id]=r=>r.error?fail(Error(r.error.message)):ok(r.result)
  chrome.stdio[3].write(JSON.stringify({id,method,params,sessionId})+'\0')
 })
}
async function check(expression){
 const r=await send('Runtime.evaluate',{expression,returnByValue:true})
 if(!r.result.value)throw Error(expression)
}
async function key(key,code){
 for(const type of ['keyDown','keyUp'])await send('Input.dispatchKeyEvent',{type,key,text:code===13&&type==='keyDown'?'\r':'',windowsVirtualKeyCode:code})
}
async function shot(file){
 const {cssContentSize:c}=await send('Page.getLayoutMetrics')
 const r=await send('Page.captureScreenshot',{captureBeyondViewport:true,clip:{x:0,y:0,width:c.width,height:c.height,scale:1}})
 fs.writeFileSync(file,Buffer.from(r.data,'base64'))
}
async function main(){
 const target=(await send('Target.getTargets')).targetInfos.find(t=>t.type==='page')
 sessionId=(await send('Target.attachToTarget',{targetId:target.targetId,flatten:true})).sessionId
 for(const d of ['Runtime','Network','Page','Log']) await send(d+'.enable')
 console.log((await send('Browser.getVersion')).product)
 for(const width of [1280,390,320]){
  await send('Emulation.setDeviceMetricsOverride',{width,height:844,deviceScaleFactor:1,mobile:width<500})
  await send('Page.navigate',{url})
  await new Promise(r=>setTimeout(r,500))
  await check("document.readyState==='complete' && $('choices').children.length===3")
  await key('Tab',9);await check("document.activeElement.id==='lang'")
  await key('Enter',13);await check('en===1')
  await check("($('size').click(),document.body.classList.contains('large'))")
  for(let l=1;l>=0;l--){
   for(let j=0;j<3;j++){
    await check("($('tabs').children["+j+"].click(),m==="+j+")")
    for(let i=0;i<3;i++){
     await check("($('choices').children["+i+"].click(), $('feedback').textContent.includes(missions[m][5]["+i+"].split('|')["+l+"]) && document.documentElement.scrollWidth<=innerWidth && !$('next').hidden)")
    }
    await check("document.querySelectorAll('#feedback .compare').length===2 && first[m]===0 && picks[m]===2")
    if(j===0){
     await check("!$('puzzle').hidden && [0,1,2].every(i=>{ $('guesses').children[i].click();return guess===i && $('reveal').textContent.includes(en?'false alarm':'误报') && document.documentElement.scrollWidth<=innerWidth })")
     const ax=await send('Accessibility.getFullAXTree')
     if(!ax.nodes.some(n=>n.role.value==='button'&&n.name.value===(l?'Not enough clues':'线索不够')))throw Error('accessible name missing')
     await check("($('lang').click(),$('lang').click(),guess===2&&$('reveal').textContent.includes(en?'false alarm':'误报'))")
     if(l===0&&width===390)await shot('../eco-signal-004/lesson.png')
    }
    if(width===1280&&l===1&&j===0)await shot('desktop.png')
    if(width===390&&l===0&&j===1)await shot('mobile.png')
   }
   await check("($('reset').click(),m===0 && picks.every(x=>x===-1) && $('next').hidden)")
   await check("first.every(x=>x===-1)&&guess===-1&&$('puzzle').hidden")
   if(l) await check("($('lang').click(),en===0)")
  }
  await check("[0,1,2].every(j=>{if(m!==j)return false;$('choices').children[0].click();$('next').click();return true}) && m===0")
  if(width<500){
   await send('Emulation.setTouchEmulationEnabled',{enabled:true})
   const {result:{value:point}}=await send('Runtime.evaluate',{expression:"(()=>{const b=$('choices').children[0];b.scrollIntoView({block:'center'});const r=b.getBoundingClientRect();return {x:r.left+20,y:r.top+20}})()",returnByValue:true})
   await send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[point]})
   await send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
   await new Promise(r=>setTimeout(r,350))
   await check('picks[0]===0')
   console.log(width,'touch OK')
  }
  await check("($('size').click(),!document.body.classList.contains('large'))")
  console.log(width,'large text, comparisons, 18 choices + 6 puzzle choices, AX button name, overflow, language, Tab/Enter, reset and next OK')
 }
 console.log('external requests',external.length,'errors',errors.length)
 if(external.length||errors.length)throw Error('unexpected browser activity')
}
const timer=setTimeout(()=>{chrome.kill();process.exit(1)},30000)
main().catch(e=>{console.error(e.message);process.exitCode=1}).finally(()=>{clearTimeout(timer);chrome.kill()})
