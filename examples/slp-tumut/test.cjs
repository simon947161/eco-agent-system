function selfTest(m,fixture){
 let count=0
 function ok(value,label){if(!value)throw Error('FAILED '+label);count++}
 const near=(v,a)=>ok(Math.abs(v-a)<1e-7,'expected '+a+', got '+v)
 const fail=f=>{let err=false;try{f()}catch{err=true}ok(err,'reject invalid input')}
 const calc=o=>m.compute({...m.defaults,...o})
 for(const address of ['Tumut','TUMUT NSW 2720','2 South Tumut Rd, Tumut NSW 2720','Tumut 2720','5 Adelong Rd, Tumut NSW 2720, Australia','169 Wynyard Street, Tumut 2720']){
   ok(m.identify(address,'mid',true).community[2].includes('Themeda triandra'),address)
 }
 for(const address of ['Tumut Tumut','2720','Cooma NSW','Tumut Plains','South Tumut','Tumut, VIC','Tumut NSW 2000','Tumut Rd, Gundagai NSW 2722','Not Tumut','Tumut Street','']){
   ok(m.identify(address,'plain',true)===null,address)
 }
 ok(m.identify('Tumut','mid',false).community[2].length===0,'no vegetation by postcode')
 ok(m.identify('Tumut','plain',true).community[2].includes('Carex spp.'),'plain')
 ok(m.identify('Tumut','high',true).community[2].includes('Poa sieberiana'),'upper')
 near(m.climate.reduce((n,c)=>n+c.rain,0),861)
 near(Math.round(m.climate[0].et*10)/10,179.4)
 near(Math.round(m.climate[6].et*10)/10,35.5)
 const d=calc({})
 near(d.base,98.67738417490754);near(d.design,67.0454084952458)
 near(d.hours,12.8);near(d.time,11.2);near(d.sameTime,14);near(d.cover,52)
 near(calc({care:15}).time,20.4)
 near(calc({share:100}).time,7);near(calc({share:0}).time,12.8)
 near(calc({share:100}).playGap,120)
 near(calc({build:8}).firstTime,19.2);near(calc({initial:2}).firstWater,d.design+2)
 const month=m.compute(m.defaults,Array(12).fill({rain:50,et:150})).months[0]
 near(month.design,13.5);near(month.base,18.75)
 near(m.quadrats(10,3,7),40);fail(()=>m.quadrats(3,0,4));fail(()=>m.quadrats(0,0,0))
 for(const p of [{area:NaN},{effective:103},{share:-1},{visits:2.5},{efficiency:0},{next:null}])fail(()=>calc(p))
 ok(!('address' in calc({address:'private'}).inputs),'strip address')
 for(let j=0;j<1000;j++){
  const scenario=calc({share:j%101,area:1+j%659,rainScale:j%190,efficiency:1+j%100,cap:j%30})
  near(scenario.bed+scenario.lawn,scenario.inputs.area)
  ok(scenario.months.every(c=>c.base+1e-7>=c.design&&c.design>=0&&c.shortfall>=0),'water bounds')
  ok(scenario.time>=0&&scenario.cover<=scenario.bed,'positive design')
 }
 const {input,output}=fixture
 const actual=m.gardenWeek(m.defaults,1,'bed',input)
 near(actual.demand_mm[0],2.025);near(m.check(actual,output).a.end,39.780684388426174)
 fail(()=>m.request({...input,address:'private'}))
 fail(()=>m.request({...input,shift:1}))
 fail(()=>m.request({...input,demand_mm:[1]}))
 fail(()=>m.request({...input,stock_mm:80}))
 fail(()=>m.check({...input,dose_mm:3},output))
 fail(()=>m.check(input,{...output,action_authorized:true}))
 fail(()=>m.check(input,{...output,model_revision:'0.2.0'}))
 fail(()=>m.gardenWeek({...m.defaults,share:0},1,'bed',input))
 for(const area of [100.003,100.011]){
   const job={...m.defaults,area,share:100}
   near(calc(job).lawn,0);near(calc(job).mowHours,0)
   fail(()=>m.gardenWeek(job,2,'grass',input))
 }
 fail(()=>m.check(input,{...output,computed_at:123}))
 fail(()=>m.check(input,{...output,result:{...output.result,b:{...output.result.b,rows:{...output.result.b.rows,length:7}}}}))
 const caps=m.limits(m.defaults)
 near(caps.water[0],54);near(caps.play.at(-1),40);near(caps.choices.length,0)
 near(caps.maxVisits,21);near(caps.nearest.peak,17.16526138996969)
 const keep=m.limits({...m.defaults,cap:18})
 near(keep.choices.at(-1),40);ok(keep.choices.includes(40),'looser budget')
 const effort=m.limits({...m.defaults,care:20})
 ok(effort.maxVisits===null,'care alone exceeds time')
 near(m.limits({...m.defaults,play:210}).play.length,0)
 near(m.limits({...m.defaults,cap:0,k2:1}).water.length,0)
 const a=m.access(m.defaults)
 near(a.length,20);near(a.width,6);near(a.strip,4);near(a.gap,.4)
 ok(m.access({...m.defaults,gate:1}).gap<0,'gate too narrow')
 ok(!m.access({...m.defaults,share:100}).needed,'no mower needed')
 fail(()=>m.check(input,{...output,result:{...output.result,error:1}}))
 return count
}
require('./tumut.js')
const sample=require('./scenario.json')
console.log('Passed',selfTest(globalThis.Tumut,sample),'checks')
