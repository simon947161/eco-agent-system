async function checkUI(html,invoke){
 const elements={},notes=[{value:'private note'}],captured=[],urls=[]
 let checks=0
 const ok=(v,n)=>{if(!v)throw Error('Failed '+n);checks++}
 class Element{
  constructor(obj={}){Object.assign(this,{hidden:false,textContent:'',value:'',innerHTML:'',files:[],selectedIndex:0},obj)}
  insertAdjacentHTML(where,s){if(s.includes('<input'))extract(s)}
  before(other){elements[other.id]=other}
  get valueAsNumber(){return this.value===''?NaN:Number(this.value)}
  click(){if(this.onclick)return this.onclick()}
 }
 const get=id=>elements[id]
 function extract(src){
  for(const [,tag,chunk] of src.matchAll(/<(\w+)\s+([^<>]+)>/g)){
   const id=chunk.match(/\bid="([^"]+)"/)?.[1]
   if(id)elements[id]=new Element({id,value:chunk.match(/\bvalue="([^"]*)"/)?.[1]??''})
  }
 }
 const source=html.split('<script>')[1].split('</script>')[0]
 extract(html.split('<script>')[0])
 const doc={createElement:()=>new Element(),getElementById:get,querySelectorAll:()=>notes}
 for(const [key,value] of Object.entries({part:'bed',season:'bloom',month:'1',zone:'pending',soil:'unknown'}))get(key).value=value
 const fn=Function('document','window','Blob','URL','setTimeout','host',source.replace('mountTumut();','mountTumut(host);'))
 fn(doc,{print(){}},class {constructor(parts){captured.push(parts.join(''))}},{createObjectURL(){return 'blob:'},revokeObjectURL(){}},()=>{},invoke)
 const set=(k,v)=>{const el=get(k);el.value=String(v);if(el.oninput)el.oninput();else el.onchange?.()}
 const click=k=>get(k).click()
 const contains=(key,s)=>get(key).innerHTML.includes(s)||get(key).textContent.includes(s)
 ok(contains('metrics','67.05'),'initial year')
 ok(contains('limit','无法同时满足')&&contains('budget','54%')&&contains('threshold','21 次'),'conflicting requirements')
 ok(contains('compare','20.4'),'weeding stress')
 set('cap','18');ok(contains('limit','两项同时满足'),'looser budget')
 set('gate','1');ok(contains('widths','宽度不足'),'narrow entry')
 click('baseline')
 ok(contains('plants','待核'),'default unassigned')
 get('extent').checked=true;set('zone','mid')
 ok(contains('plants','Themeda triandra'),'landform')
 click('trace');ok(contains('verified','历史实调样本'),'sample')
 for(const part of ['bed','grass'])for(let j=1;j<=12;j++){
   set('month',j);set('part',part);click('trace')
   ok(contains('verified','历史实调样本')&&get('seven').innerHTML.split('<tr>').length===8,'matching sample '+j+' '+part)
 }
 set('month','1');set('part','bed')
 set('dose','2');ok(contains('verified','尚未核验'),'stale')
 click('trace');ok(contains('verified','参数已变'),'reject sample')
 click('baseline')
 set('share',100);ok(get('part').value==='bed'&&contains('metrics','7 h'),'all native')
 set('share',0);ok(get('part').value==='grass'&&contains('metrics','12.8 h'),'zero native')
 click('baseline')
 click('same');ok(contains('metrics','14 h'),'same visits')
 set('days','1,2,3');ok(get('save').disabled===true,'invalid week')
 set('days','4,0,3,0,0,2,0')
 set('area','');ok(get('out').hidden,'invalid number')
 set('area','200')
 set('address','Tumut Street, Cooma NSW 2630');click('match')
 ok(get('workspace').hidden,'exclude')
 set('address','5 Adelong Road, Tumut NSW 2720');click('match')
 ok(!get('workspace').hidden,'include')
 get('extent').checked=true;set('zone','plain')
 ok(contains('plants','Casuarina'),'floodplain')
 const a=get('scene').innerHTML
 set('season','winter');ok(a!==get('scene').innerHTML,'new season')
 click('svg');ok(captured.at(-1).includes('</svg>')&&!captured.at(-1).includes('Adelong'),'vector')
 set('count','10');set('then','3');set('now','7')
 ok(contains('survey','40'),'plot comparison')
 notes[0].value='private note';click('save')
 let report=captured.at(-1)
 ok(!/Adelong|private note/.test(report),'no address')
 click('example')
 get('project').files=[{size:report.length,text:async()=>report}];await get('project').onchange()
 ok(get('zone').value==='plain'&&get('season').value==='winter'&&contains('survey','40'),'roundtrip')
 get('project').files=[{size:100,text:async()=>'{"schema":"invalid"}'}]
 await get('project').onchange()
 ok(contains('feedback','未导入'),'reject')
 click('baseline')
 if(invoke){
  await click('live')
  ok(contains('verified','在线 GEGG'),'live')
  const live=get('verified').textContent
  const pending=click('live');set('capacity',62)
  await pending
  ok(!contains('verified','在线 GEGG'),'stale reply')
  return {checks,live}
 }
 return {checks}
}
const fs=require('node:fs')
const html=fs.readFileSync(__dirname+'/tumut.html','utf8')
const sample=require('./scenario.json')
if(!html.includes(fs.readFileSync(__dirname+'/tumut.js','utf8')))throw Error('stale inline copy')
checkUI(html,async input=>{require('node:assert/strict').deepEqual(input,sample.input);return sample.output}).then(r=>console.log('Controller checks with offline fixture',r.checks)).catch(e=>{console.error(e);process.exitCode=1})
