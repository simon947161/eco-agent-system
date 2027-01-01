/* Smart Landscape Practice, Tumut demonstrator. No location data leaves this module.
   Climate data (adapted): C3S ERA5, via Open-Meteo / weather-au.com, CC BY 4.0.
   Inputs are scenario parameters, not calibration or approvals. */
(function(root){
'use strict'
const rain = [53,53,47,44,60,93,84,92,97,80,87,71]
const hi = [29,28.1,25,20.5,15.7,12.3,11.2,12.4,15.6,19.5,23,26.1]
const lo = [16.6,16.2,13.3,9.3,5.8,3.9,2.7,3,5.4,8.2,11.6,14.2]
const days = [31,28,31,30,31,30,31,31,30,31,30,31]
const communities={
 pending:['地形待核 · No assignment','先核对地形、填土和雨后退水。低洼花坛不能直接认作河流漫滩。',[]],
 plain:['河岸红桉疏林 · River Red Gum Woodland','参照河流冲积平原。先查洪水痕迹和退水时长。大树为识别标志。',['Eucalyptus camaldulensis','Casuarina cunninghamiana','Carex spp.','Juncus spp.']],
 mid:['红弦皮桉疏林 · Red Stringybark Woodland','低坡至中坡。土壤变化大，分别核对背阴林下与向阳林缘的光、水和根域。',['Microlaena stipoides','Themeda triandra','Dodonaea viscosa subsp. angustissima']],
 high:['山地林 · Montane woodland / forest','上坡。分开观察风口与背风面，确认霜冻暴露、土层厚度和根系范围。',['Eucalyptus pauciflora','Bursaria spinosa','Poa sieberiana']]
}
function match(address){
 const txt=String(address||'').normalize('NFKC').toLowerCase().replace(/[.,]/g,' ').replace(/\s+/g,' ').trim()
 const tail=txt.match(/(?:^| )tumut(?: (?:nsw|new south wales))?(?: 2720)?(?: australia)?$/)
 if(!tail)return false
 const before=txt.slice(0,tail.index).trim()
 if(before && !/(?:^| )(st|street|rd|road|drive|dr|lane|ln|ave|avenue|cres|crescent|close|cl|ct|court|way|hwy|highway|pl|place|parade|pde|terrace|tce|circuit|cct|grove|gr|square|sq|boulevard|blvd|walk|view|heights|rise|row|trail|track|esplanade|esp|gardens|loop|mews|parkway|pkwy|commons|cove)$/.test(before))return false
 // Match an Australian locality at the end, never "Tumut Street, Cooma" or postcode alone.
 return true
}
function identify(address,zone,verified){
 if(!match(address))return null
 if(!Object.hasOwn(communities,zone))throw Error('地形不在表内')
 return {locality:'Tumut NSW',period:'1991–2020',scale:'regional grid',community:communities[verified===true?zone:'pending']}
}
// FAO 56 (21–25,52). Daily extraterrestrial radiation, MJ/m²/day to mm.
// Approximate mean using mean daily extrema for each month of a 365-day year.
function et0(m){
 const phi=-35.3*Math.PI/180
 let sum=0
 for(let i=1;i<=days[m];i++){
   const day=i+days.slice(0,m).reduce((a,b)=>a+b,0)
   const angle=2*Math.PI*day/365
   const d=0.409*Math.sin(angle-1.39)
   const w=Math.acos(-Math.tan(phi)*Math.tan(d))
   sum+=1440/Math.PI*0.0820*(1+0.033*Math.cos(angle))*
     (w*Math.sin(phi)*Math.sin(d)+Math.cos(phi)*Math.cos(d)*Math.sin(w))
 }
 return 0.0023*((hi[m]+lo[m])/2+17.8)*Math.sqrt(hi[m]-lo[m])*0.408*sum
}
const climate=rain.map((p,m)=>({month:m+1,rain:p,high:hi[m],low:lo[m],et:et0(m)}))
// Parameter name: [default,min,max,unit,label]. No contact or free text in exports.
const specification={
 area:[200,1,10000,'m²','可改造种植面积'], share:[40,0,100,'%','改作混植带比例'], 
 play:[120,0,10000,'m²','须保留的活动草坪'],cover:[65,0,100,'%','混植带乡土覆盖假设'],
 frontage:[10,0.1,1000,'m','矩形示例的总宽度'],gate:[1.5,0,50,'m','进场最窄净宽'],machine:[1.1,0.01,20,'m','设备实际外宽'],
 k1:[0.7,0,2,'K','草坪系数'],k2:[0.35,0,2,'K','混植系数'],
 effective:[60,0,100,'%','有效雨量比例'],efficiency:[80,1,100,'%','灌溉效率'],
 rainScale:[100,0,250,'%','降雨相对常值'],etScale:[100,0,250,'%','蒸散相对估算'],
 cap:[15,0,1e6,'kL','每月可用补灌上限'],
 visits:[24,0,366,'次/年','原剪草次数'],next:[18,0,366,'次/年','改后剪草次数'],
 setup:[12,0,720,'分/次','准备和清理'],speed:[10,0,720,'分/100 m²','机剪时间'],
 edge:[4,0,720,'分/次','新增补边和搬运'],care:[3.5,0,1000,'时/100 m²·年','混植区年养护'],
 initial:[0,0,1e6,'kL','首年额外定植水'],build:[0,0,1e6,'人时','首年施工及额外照料']
}
const defaults=Object.fromEntries(Object.entries(specification).map(([k,v])=>[k,v[0]]))
function bound(x,min,max,label){
 if(!Number.isFinite(x)||x<min||x>max)throw Error(label+'需在 '+min+' 至 '+max+' 之间')
 return x
}
function clean(p){
 const safe={}
 for(const [k,[,min,max,,label]] of Object.entries(specification)){
  safe[k]=bound(p[k],min,max,label)
  if((k==='visits'||k==='next')&&!Number.isInteger(p[k]))throw Error(label+'须为整数')
 }
 return safe
}
function compute(raw,custom=null){
 const p=clean(raw),bed=p.share===100?p.area:p.area*p.share/100,lawn=p.area-bed
 if(custom!==null&&(!Array.isArray(custom)||custom.length!==12))throw Error('需十二个月的气候输入')
 const months=climate.map((c,i)=>{
   const et=bound(custom?custom[i]?.et:c.et,0,1500,'ET₀')*p.etScale/100
   const rain=bound(custom?custom[i]?.rain:c.rain,0,5000,'降雨')*p.rainScale/100
   const effective=rain*p.effective/100
   const gross=(area,k)=>area*Math.max(0,et*k-effective)/(p.efficiency/100)/1000
   const base=gross(p.area,p.k1),grass=gross(lawn,p.k1),plants=gross(bed,p.k2)
   const design=grass+plants
   return {month:i+1,et,rain,effective,base,grass,plants,design,shortfall:Math.max(0,design-p.cap)}
 })
 const sum=k=>months.reduce((acc,m)=>acc+m[k],0)
 const hours=p.visits*(p.setup+p.speed*p.area/100)/60
 const n=lawn===0?0:bed===0?p.visits:p.next
 const each=lawn===0?0:(p.setup+p.speed*lawn/100+(bed>0?p.edge:0))/60
 const garden=bed*p.care/100
 const time=n*each+garden
 return {inputs:p,months,bed,lawn,cover:bed*p.cover/100,playGap:Math.max(0,p.play-lawn),
  base:sum('base'),design:sum('design'),shortfall:sum('shortfall'),firstWater:sum('design')+p.initial,
  hours,time,sameTime:each*p.visits+garden,mowHours:n*each,garden,firstTime:time+p.build,
  peak:months.reduce((a,b)=>b.design>a.design?b:a),over:months.filter(m=>m.shortfall>1e-8).map(m=>m.month)}
}
function quadrats(n,b,a){
 if(![n,b,a].every(Number.isInteger)||n<=0||b<0||a<0||b>n||a>n)throw Error('请核对样方总数与两次出现数')
 return 100*(a-b)/n
}

// Enumerate the same whole-percentage points available on the slider.
// Resource constraints only. Do not translate a feasible area to a plant list.
function limits(raw){
 const p=clean(raw),choices=[],water=[],play=[]
 let nearest=null
 for(let share=0;share<=100;share++){
   const r=compute({...p,share})
   if(!r.over.length)water.push(share)
   if(r.playGap<=1e-8){
    play.push(share)
    if(!r.over.length)choices.push(share)
    if(!nearest||r.peak.design<nearest.peak-1e-8)nearest={share,peak:r.peak.design}
   }
 }
 const r=compute(p)
 let maxVisits=null
 if(r.lawn>0&&r.bed>0){
   const hours=(p.setup+p.speed*r.lawn/100+p.edge)/60
   for(let n=0;n<=366;n++)if(n*hours+r.garden<r.hours-1e-8)maxVisits=n
 }
 return {water,play,choices,nearest,maxVisits}
}
// Rectangular sketch with one continuous lawn and an adjacent planting strip.
// Width comparisons are a screen for obvious conflicts only.
function access(raw){
 const p=clean(raw),r=compute(p)
 const length=p.area/p.frontage
 const width=r.lawn/length,strip=r.bed/length
 const bottleneck=Math.min(width,p.gate)
 return {length,width,strip,bottleneck,gap:bottleneck-p.machine,needed:r.lawn>0}
}
const model='ecoengine.water_7d'
const revision='0.1.0'
const digest='861c246bb8c97da502875c9922e924cdde062ec2ab4d2be3f75944ea55cf97e7'
function request(w){
 const keys=['capacity_mm','demand_mm','dose_mm','rain_mm','shift','stock_mm']
 if(!w||Object.keys(w).sort().join()!==keys.join()||typeof w.shift!=='boolean')throw Error('水量参数不完整或含多余字段')
 function week(a){
  if(!Array.isArray(a)||a.length!==7)throw Error('雨量和需求各填七日')
  return Array.from(a,n=>bound(n,0,1000,'每日水量'))
 }
 const capacity_mm=bound(w.capacity_mm,.001,1000,'容量')
 return {model_id:model,input:{capacity_mm,stock_mm:bound(w.stock_mm,0,capacity_mm,'初存'),
 rain_mm:week(w.rain_mm),demand_mm:week(w.demand_mm),dose_mm:bound(w.dose_mm,0,1000,'首日净灌水'),shift:w.shift}}
}
// Independent numerical check of GEGG v0.1.0. A/B differ only by day-one application.
function localPair(w){
 const p=request(w).input,c=p.capacity_mm
 function bucket(dose){
  let s=p.stock_mm
  const rows=p.rain_mm.map((r,i)=>{
   const inflow=s+r+(i===0?dose:0)
   const q=Math.max(0,inflow-c),wet=Math.min(c,inflow)
   const et=Math.min(wet,p.demand_mm[i]*(wet/c))
   const d=(p.shift ? .85 : .5)*Math.max(0,wet-et-c*(p.shift ? .60 : .75))
   s=wet-et-d
   return {end:s,q,et,d}
  })
  const total=k=>rows.reduce((n,r)=>n+r[k],0)
  return {start:p.stock_mm,end:s,d:total('d'),q:total('q'),et:total('et'),rows}
 }
 return {a:bucket(0),b:bucket(p.dose_mm)}
}
function check(w,answer){
 const {schema_version,model_id,model_revision,source_sha256,computed_at,evidence_status,action_authorized,valid_time_semantics,result}=answer||{}
 if(schema_version!==revision||model_id!==model||model_revision!==revision||source_sha256!==digest||
  typeof computed_at!=='string'||!/^\d{4}-\d\d-\d\dT[\d:.]+Z$/.test(computed_at)||!Number.isFinite(Date.parse(computed_at))||action_authorized!==false||evidence_status!=='SCENARIO_ONLY'||
  valid_time_semantics!=='7 relative days'||result?.unit!=='mm'||result.status!=='SCENARIO_ONLY')
    throw Error('接口版本、单位或证据标记不符')
 const ref=localPair(w)
 let max=0
 function compare(x,y){
   if(!Number.isFinite(y)||Math.abs(x-y)>1e-7)throw Error('七日收支与输入不符')
   max=Math.max(max,Math.abs(x-y))
 }
 compare(0,result.error)
 for(const k of ['a','b']){
   const got=result[k],want=ref[k]
   if(!Array.isArray(got?.rows)||got.rows.length!==7)throw Error('缺少七日明细')
   for(const f of ['start','end','q','et','d'])compare(want[f],got[f])
   compare(0,got.maxErr);compare(0,got.cumErr)
   want.rows.forEach((row,i)=>{compare(0,got.rows[i].err);for(const f of ['end','q','et','d'])compare(row[f],got.rows[i][f])})
   compare(w.stock_mm+w.rain_mm.reduce((a,b)=>a+b,0)+(k==='b'?w.dose_mm:0),got.end+got.et+got.q+got.d)
 }
 if(!Array.isArray(result.extra)||result.extra.length!==4)throw Error('缺少情景差值')
 ;['end','q','et','d'].forEach((k,i)=>compare(ref.b[k]-ref.a[k],result.extra[i]))
 return {computed_at,model_id,model_revision,evidence_status,source_sha256,unit:'mm',maxError:max,...ref}
}
// inject an already authorised GEGG MCP caller. Do not pass raw app state to the connector.
async function connect(w,invoke){
 const snapshot=request(w).input
 const r=await invoke(request(snapshot).input)
 const raw=r?.structuredContent??(r?.content?.[0]?.text?JSON.parse(r.content[0].text):r)
 return check(snapshot,raw)
}
function gardenWeek(raw,month,cover,week){
 bound(month,1,12,'月份')
 if(!Number.isInteger(month)||!['grass','bed'].includes(cover))throw Error('请选择分区和月份')
 const study=compute(raw)
 if(!(cover==='grass'?study.lawn:study.bed))throw Error('所选分区没有面积')
 const demand=study.months[month-1].et*(cover==='grass'?raw.k1:raw.k2)/days[month-1]
 return request({...week,demand_mm:Array(7).fill(Math.round(demand*1000)/1000)}).input
}
root.Tumut={specification,defaults,identify,climate,compute,quadrats,limits,access,request,check,localPair,connect,gardenWeek}
})(globalThis)
