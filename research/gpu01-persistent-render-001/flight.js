// Resident WebGL renderer. No external URLs or remotely supplied commands.
async function measure(){
 const ext=g.getExtension('WEBGL_debug_renderer_info')
 const device=ext?g.getParameter(ext.UNMASKED_RENDERER_WEBGL):'unknown'
 const send=async (path,body)=>{
  const res=await fetch('./'+path,{method:'POST',body})
  if(!res.ok)throw Error('stop')
  return res.json()
 }
 const read=new Uint8Array(16*16*4)
 function sample(){
  draw()
  g.readPixels(952,532,16,16,g.RGBA,g.UNSIGNED_BYTE,read)
  if(g.isContextLost()||g.getError()||errors.length||read[3]!==255)throw Error('WebGL')
  return read.reduce((k,b)=>(Math.imul(k,31)+b)>>>0,0)
 }
 const out=document.createElement('canvas');out.width=canvas.width;out.height=canvas.height
 const ctx=out.getContext('2d')
 function flight(job){
  const u=job.i/239,phase=u*u*(3-2*u)
  lon=job.start[0]+phase*(job.end[0]-job.start[0])
  lat=job.start[1]+phase*(job.end[1]-job.start[1])
  zoom=1.34-.44*Math.sin(phase*pi);t=150
  sample()
  ctx.drawImage(canvas,0,0)
  const shade=ctx.createLinearGradient(0,0,750,0)
  shade.addColorStop(0,'#031121f5');shade.addColorStop(1,'#03112100')
  ctx.fillStyle=shade;ctx.fillRect(0,0,750,1080)
  function text(label,x,y,size,color='#e6f3f8',weight=400){
   ctx.font=weight+' '+size+'px "Segoe UI", "Microsoft YaHei", sans-serif'
   ctx.fillStyle=color;ctx.fillText(label,x,y)
  }
  const mint='#8aecd2',gold='#ffd095'
  text('L I V I N G    E A R T H     /     0 3',82,100,23,mint,600)
  text('日照图集    ·    越过赤道',80,168,32)
  text('澳大利亚',78,434,61,'#fff',600)
  text('TUMUT    /    35.30° S',84,480,23,mint)
  ctx.fillStyle=mint;ctx.fillRect(87,512,2,57)
  text('哈尔滨',78,655,61,'#fff',600)
  text('HARBIN    /    45.76° N',84,702,23,gold)
  text('UTC 02:30     /     云层与光照为示意',82,970,21)
  text(coords(lon,lat),1480,970,25)
  ctx.fillStyle='#ffffff50';ctx.fillRect(84,1005,1750,3)
  ctx.fillStyle=mint;ctx.fillRect(84,1005,1750*u,3)
  function pin(x,y,name,color){
   const a=(x-lon)*degree,b=y*degree,c=lat*degree
   if(Math.sin(b)*Math.sin(c)+Math.cos(b)*Math.cos(c)*Math.cos(a)<.12)return
   const X=960+r*zoom*Math.sin(a)*Math.cos(b)
   const Y=540-r*zoom*(Math.cos(c)*Math.sin(b)-Math.sin(c)*Math.cos(b)*Math.cos(a))
   ctx.strokeStyle=color;ctx.lineWidth=2;ctx.beginPath();ctx.arc(X,Y,11,0,2*pi);ctx.stroke()
   ctx.fillStyle=color;ctx.beginPath();ctx.arc(X,Y,5,0,2*pi);ctx.fill()
   ctx.fillStyle='#031121cc';ctx.fillRect(X+22,Y-22,126,44)
   text(name,X+34,Y+8,21,color,600)
  }
  pin(...job.start,'TUMUT',mint);pin(...job.end,'HARBIN',gold)
 }
 let next=await send('ready',JSON.stringify({device,pixel:sample()}))
 while(next.kind==='frame'){
  flight(next)
  next=await send('f'+next.i,await new Promise(ok=>out.toBlob(ok,'image/png')))
 }
 if(next.kind==='sweep'){
  let count=0,prev=performance.now(),ids=[]
  do{
   const start=performance.now()
   lon=(count*.23)%360-180;lat=60*Math.sin(.006*count)
   zoom=.96+.22*Math.cos(.012*count);t=(count*2)%1440
   ids.push(sample());count++
   await new Promise(ok=>setTimeout(ok,Math.max(10,190-performance.now()+start)))
   if(performance.now()-prev>1950){
    next=await send('pulse',JSON.stringify({count,ids}))
    prev=performance.now();ids=[]
   }
  }while(next.kind==='sweep')
 }
}
