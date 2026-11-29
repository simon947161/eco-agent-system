/* ClimateOS original isometric watershed illustration. No source art, map tiles or external libraries.
   WatershedScene.mount(canvas, { sector, lang, onSelect }) → {setTime, setActive, setPaused, destroy}. */
(() => {
  'use strict';
  const VILLAGES = {
    factory: {x:162,y:97,zh:'食品工厂',en:'Food factory',color:'#946749'},
    farm:    {x:-143,y:-83,zh:'灌溉农场',en:'Irrigation farm',color:'#6f8645'},
    fishery: {x:-145,y:39,zh:'淡水鱼塘',en:'Fish ponds',color:'#347e8b'},
    forest:  {x:137,y:-109,zh:'山地林场',en:'Upland forest',color:'#477b61'}
  };
  const FACILITIES = {
    factory:{cold:[-26,10,-18,'制冷车间','Cold store'],tank:[32,-12,-20,'储热罐','Heat store'],wash:[48,22,-11,'清洗车间','Wash house']},
    farm:{intake:[-64,32,-5,'取水泵站','Intake pump'],field:[2,-4,0,'灌溉田块','Crop field'],drain:[60,21,-1,'排水沟','Drain']},
    fishery:{inlet:[-82,-15,0,'进水口','Inlet'],pond:[-2,-5,0,'养殖塘','Fish pond'],outlet:[64,12,0,'出水口','Outlet']},
    forest:{stand:[18,-1,-13,'山脊林分','Ridge stand'],track:[13,46,0,'坡面林道','Slope track'],buffer:[-37,106,-5,'河岸缓冲带','Riparian buffer']}
  };
  const PATHS = {
    factory:[[-26,12],[-13,19],[8,7],[26,-5],[32,-12],[41,-5],[34,1],[53,12],[48,22]],
    farm:[[-64,32],[-48,23],[-42,13],[-10,0],[2,-4],[16,-3],[39,9],[60,21]],
    fishery:[[-82,-15],[-57,-27],[-32,-10],[-2,-5],[23,8],[44,20],[64,12]],
    forest:[[18,-1],[19,10],[23,22],[19,34],[13,46],[11,54],[1,62],[-6,72],[-9,82],[-17,91],[-26,97],[-37,106]]
  };
  const iso=(u,v,z=0)=>[(u-v)*.87,(u+v)*.43-z];
  const rnd=seed=>()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  // All ground geometry shares this illustrative local plane in metres. The river
  // surface falls to the right; the same field supplies tint, hillshade and contours.
  const river=x=>-4+.055*x+11*Math.sin(x/65)+4.8*Math.sin(x/113);
  const riverSlope=x=>.055+11/65*Math.cos(x/65)+4.8/113*Math.cos(x/113);
  const half=x=>11.5+1.8*Math.cos(x/99+.2);
  const smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t)};
  const mound=(a,b)=>Math.exp(-a*a-b*b);
  function elevation(x,y){
    const offset=y-river(x), bank=Math.max(0, Math.abs(offset)-half(x));
    const channel=103-.022*x;
    if(offset<0){
      const hills=49*mound((x-141)/84,(bank-117)/46)+19*mound((x-237)/100,(bank-131)/60)
        +10.6*mound((x+246)/94,(bank-119)/58);
      return channel+.049*bank+.065*Math.max(0,bank-88)+smooth(8,45,bank)*hills;
    }
    const eastBench=.9+6.7*smooth(-18,85,x);
    return channel+.021*bank+eastBench*smooth(10,43,bank)+
      12*mound((x-360)/110,(bank-161)/60)*smooth(37,88,bank);
  }
  // A cross-section normal to the local channel tangent also fixes the geometry
  // of the bridge, planking, abutments and the two approach centrelines.
  const crossingX=-18, tangentLength=Math.hypot(1,riverSlope(crossingX));
  const tangent=[1/tangentLength,riverSlope(crossingX)/tangentLength];
  const normal=[-tangent[1],tangent[0]], crossing=[crossingX,river(crossingX)];
  const crossingPoint=d=>[crossing[0]+normal[0]*d,crossing[1]+normal[1]*d];
  const span=half(crossingX)+4, bridge=[crossingPoint(-span),crossingPoint(span)];
  // This gently climbing forest road traverses the lower wooded slope. Its
  // elevation varies smoothly instead of riding an index contour exactly.
  function slopeTrackY(x){
    const level=elevation(28,-68)+9.6*smooth(28,185,x)-7.5*smooth(194,313,x);
    let near=river(x)-half(x),far=near-112;
    for(let i=0;i<28;i++){
      const m=(near+far)/2;
      if(elevation(x,m)<level)near=m;else far=m;
    }
    return (near+far)/2;
  }
  const track=[];
  for(let x=28;x<=310;x+=3)track.push([x,slopeTrackY(x)]);
  // Trace a hillside swale downhill until it enters the main river. Its path is
  // generated from the gradient rather than a decorative line across contours.
  const swale=[[184,-108]];
  for(let i=0;i<230;i++){
    const [x,y]=swale[swale.length-1];
    if(y>=river(x)-half(x)+.5)break;
    const dx=elevation(x+.5,y)-elevation(x-.5,y),dy=elevation(x,y+.5)-elevation(x,y-.5);
    const length=Math.hypot(dx,dy);
    if(length<.000001)break;
    swale.push([x-dx*1.2/length,y-dy*1.2/length]);
  }
  const forestTrackPoint=[150,slopeTrackY(150)];
  FACILITIES.forest.track[1]=forestTrackPoint[1]-VILLAGES.forest.y;
  PATHS.forest[4][1]=FACILITIES.forest.track[1];
  const riverBufferPoint=[100,river(100)-half(100)-5];
  FACILITIES.forest.buffer[1]=riverBufferPoint[1]-VILLAGES.forest.y;
  PATHS.forest[PATHS.forest.length-1][1]=FACILITIES.forest.buffer[1];
  // A straight cross-valley transect crosses this illustrative high point and
  // the river centre before terminating on the opposite industrial terrace.
  const sectionX=146, bankB=100;
  let crestY=-150;
  for(let y=-149;y<-72;y+=.25)if(elevation(sectionX,y)>elevation(sectionX,crestY))crestY=y;
  const sectionEnds=[[sectionX,crestY],[sectionX,bankB]];
  const riverDistance=river(sectionX)-crestY, sectionLength=bankB-crestY;
  const distances=[0,riverDistance,sectionLength];
  for(let d=2;d<sectionLength;d+=2)distances.push(d);
  const section=Object.freeze({
    unit:'m',riverDistance,
    points:Object.freeze([...new Set(distances)].sort((a,b)=>a-b).map(distance=>Object.freeze({
      distance, elevation:elevation(sectionX,crestY+distance)
    })))
  });
  const project=(s,k)=>{const n=FACILITIES[s][k],o=VILLAGES[s];return [o.x+n[0],o.y+n[1]+n[2]]};
  function primitives(c) {
    function path(points,close=false){
      c.beginPath();for(let i=0;i<points.length;i++){const p=points[i];if(i)c.lineTo(p[0],p[1]);else c.moveTo(p[0],p[1])}
      if(close)c.closePath();
    }
    function poly(points,fill,edge=null,w=.55){
      path(points,true);c.fillStyle=fill;c.fill();if(edge){c.strokeStyle=edge;c.lineWidth=w;c.stroke()}
    }
    function line(points,color,width=1,dash=null){
      path(points);c.strokeStyle=color;c.lineWidth=width;
      if(dash)c.setLineDash(dash);c.stroke();if(dash)c.setLineDash([]);
    }
    function oval(x,y,rx,ry,color,rotation=0){
      c.beginPath();c.ellipse(x,y,rx,ry,rotation,0,Math.PI*2);c.fillStyle=color;c.fill();
    }
    const panel=(x,y,w,d,z=0)=>[[0,0],[w,0],[w,d],[0,d]].map(([u,v])=>{const [a,b]=iso(u,v,z);return[x+a,y+b]});
    const p3=(x,y,u,v,z=0)=>{const [a,b]=iso(u,v,z);return [x+a,y+b]};
    function cube(x,y,w,d,h,top,left,right,base=0,edge='#5c6b624d'){
      const t=panel(x,y,w,d,h+base),b=panel(x,y,w,d,base);
      poly([b[2],b[3],t[3],t[2]],left,edge);poly([b[1],b[2],t[2],t[1]],right,edge);poly(t,top,edge);
    }
    return {poly,line,oval,panel,p3,cube};
  }
  const groundGrid=7, tileMemo=new Map(), lineMemo=new Map();
  const terrainPalette=[[0,[195,200,157]],[4,[211,208,161]],[9,[212,205,154]],[17,[198,191,143]],
    [28,[180,174,130]],[42,[157,158,116]],[60,[135,144,108]],[83,[123,133,106]]];
  function tilePoint(x,y){
    const key=x+','+y;
    if(!tileMemo.has(key))tileMemo.set(key,elevation(x,y));
    return tileMemo.get(key);
  }
  function shaded(x,y,z){
    const relief=Math.max(0,z-(103-.022*x));
    let i=1;while(i<terrainPalette.length-1&&terrainPalette[i][0]<relief)i++;
    const [z0,a]=terrainPalette[i-1],[z1,b]=terrainPalette[i],t=clamp((relief-z0)/(z1-z0),0,1);
    const dx=(elevation(x+2,y)-elevation(x-2,y))/4,dy=(elevation(x,y+2)-elevation(x,y-2))/4;
    const light=clamp((-dx*.50-dy*.87)*22,-20,20);
    return 'rgb('+a.map((v,j)=>Math.round(v+(b[j]-v)*t+light)).join(',')+')';
  }
  function groundTiles(c,bounds){
    const {poly}=primitives(c),[left,top,right,bottom]=bounds,n=groundGrid;
    for(let y=Math.floor(top/n)*n;y<bottom;y+=n)for(let x=Math.floor(left/n)*n;x<right;x+=n){
      const key=x+','+y;
      let tile=lineMemo.get(key);
      if(!tile){
        const pts=[[x,y],[x+n,y],[x+n,y+n],[x,y+n]];
        const h=pts.map(([px,py])=>tilePoint(px,py)),segments=[];
        // Marching triangles has no ambiguous saddle case. Both triangles
        // interpolate the identical height at their shared diagonal.
        for(const ids of [[0,1,2],[0,2,3]]){
          const low=Math.min(...ids.map(i=>h[i])),high=Math.max(...ids.map(i=>h[i]));
          for(let level=Math.ceil(low/5)*5;level<=high;level+=5){
            const hits=[];
            for(let a=0;a<3;a++){const i=ids[a],j=ids[(a+1)%3];
              if((h[i]<level)===(h[j]<level))continue;
              const f=(level-h[i])/(h[j]-h[i]);
              hits.push([pts[i][0]+f*(pts[j][0]-pts[i][0]),pts[i][1]+f*(pts[j][1]-pts[i][1])]);
            }
            if(hits.length===2)segments.push([hits[0],hits[1],level]);
          }
        }
        tile={color:shaded(x+n/2,y+n/2,elevation(x+n/2,y+n/2)),segments};lineMemo.set(key,tile);
      }
      c.fillStyle=tile.color;c.fillRect(x-.09,y-.09,n+.18,n+.18);
    }
    for(const step of [false,true]){
      c.beginPath();
      for(let y=Math.floor(top/n)*n;y<bottom;y+=n)for(let x=Math.floor(left/n)*n;x<right;x+=n)
        for(const [a,b,level] of lineMemo.get(x+','+y).segments){
          if((level%10===0)!==step)continue;c.moveTo(...a);c.lineTo(...b);
        }
      c.strokeStyle=step?'#807c56b0':'#89836196';c.lineWidth=step?.83:.50;c.stroke();
    }
  }
  function terrain(c,bounds){
    const {poly,line,oval}=primitives(c),random=rnd(981);
    groundTiles(c,bounds);
    // Water has its own directional texture, floodplain and a vegetated margin.
    const upper=[],lower=[];
    for(let x=-1250;x<=1250;x+=5){upper.push([x,river(x)-half(x)]);lower.push([x,river(x)+half(x)])}
    poly([...upper.map(([x,y])=>[x,y-4.4]),...lower.map(([x,y])=>[x,y+4]).reverse()],'#8caa80');
    poly([...upper.map(([x,y])=>[x,y-1.4]),...lower.map(([x,y])=>[x,y+1.8]).reverse()],'#d3c499');
    poly([...upper,...lower.slice().reverse()],'#5b9e9e');
    line(swale,'#9ca980',2.8);line(swale,'#769e93',.9);
    for(let k=0;k<6;k++){
      const pts=[];for(let x=-1100;x<1100;x+=6)pts.push([x,river(x)+half(x)*(-.90+k*.36)+Math.sin(x/19+k)*.52]);
      line(pts,k===5?'#b8d8c5':'#40858a72',k===5?.88:.65);
    }
    for(let i=0;i<950;i++){
      const x=random()*1550-775,y=river(x)+(random()*1.68-.84)*half(x),width=random()*4+.6;
      line([[x,y],[x+width,y+riverSlope(x)*width]],random()>.42?'#c5e2cfaa':'#45888c90',.49);
    }
    for(let i=0;i<610;i++){
      const x=random()*1550-775,y=river(x)+(random()>.5?1:-1)*(half(x)+random()*2);
      oval(x,y,.5+random()*1,.25+random()*.4,random()>.45?'#c1bd90':'#75967b');
    }
  }
  function road(c,pts,width,main=false){
    const {line}=primitives(c);line(pts,main?'#897f6b':'#9c9276',width+1.8);
    line(pts,main?'#d6c9a7':'#d5be98',width);
    if(main)line(pts,'#f4e3bd',.56,[3.5,6]);
  }
  // Valley roads stay above the relevant bank. The north approach reaches a
  // fork on a low terrace; the south approach curves into the valley road.
  const northApproach=[...bridge.slice(0,1),crossingPoint(-30),crossingPoint(-39),[-4,-59],[9,-66],[28,-68]];
  const southApproach=[bridge[1],crossingPoint(31),crossingPoint(41),[-21,44],[-11,51],[4,54],[26,53]];
  const farmLane=[[-540,-82],[-345,-74],[-274,-70],[-244,-66],[-224,-62],[-207,-54],[-188,-48],[-158,-45],[-129,-43],[-95,-41],[-66,-40],[-46,-41],[-24,-47],northApproach[2]];
  const southRoad=[[-600,62],[-401,68],[-318,77],[-276,84],[-239,88],[-181,90],[-140,88],[-105,79],[-67,68],[-41,58],[-14,55],[4,54],[26,53],[54,50],[78,49],[107,46],[150,44],[190,44],[230,48],[279,56],[302,61],[390,69],[660,66]];
  
  const factoryLane=[[302,61],[283,65],[267,72],[257,84],[252,96],[235,103],[216,108]];
  const fishLane=[[-105,79],[-109,76],[-103,69],[-101,62],[-104,56]];
  function landscapeRoads(c){
    const {line,poly}=primitives(c);
    road(c,southRoad,5.2,true);road(c,northApproach,4.7,true);road(c,southApproach,4.7,true);
    road(c,farmLane,3.7);road(c,track,3.05);road(c,factoryLane,3.05);road(c,fishLane,2.5);
    // Retain the intermittent waterway's passage under the unsealed forest track.
    const culvert=swale.reduce((a,b)=>Math.abs(b[1]-slopeTrackY(b[0]))<Math.abs(a[1]-slopeTrackY(a[0]))?b:a);
    const [cx,cy]=culvert;
    for(const sign of [-1,1])line([[cx-1.8,cy+sign*2],[cx+2,cy+sign*1.2]],'#77867a',.9);
    const along=(d,t)=>[crossing[0]+d*normal[0]+t*tangent[0],crossing[1]+d*normal[1]+t*tangent[1]];
    for(const sign of [-1,1]){
      const d=sign*(span-.8);poly([along(d-1.2,-5),along(d-1.2,5),along(d+1.2,5),along(d+1.2,-5)],'#9b9b89');
    }
    line(bridge,'#667b71',8);line(bridge,'#c1ad8b',6.4);
    for(let d=-span+1;d<span;d+=3.2)line([along(d,-3.2),along(d,3.2)],'#947e60',.57);
    for(const side of [-3.8,3.8]){
      const rail=bridge.map((v,i)=>along((i?1:-1)*span,side));
      for(let i=0;i<=4;i++){const [x,y]=along(-span+2*span*i/4,side);line([[x,y],[x,y-2.3]],'#6f7767',.7)}
      line(rail.map(([x,y])=>[x,y-2.3]),'#657b71',.82);
    }
  }
  const routeSegments=[northApproach,southApproach,farmLane,southRoad,factoryLane,fishLane,track]
    .flatMap(points=>points.slice(1).map((b,i)=>[points[i],b]));
  function nearRoad(x,y,radius){
    for(const [[ax,ay],[bx,by]] of routeSegments){
      if(x<Math.min(ax,bx)-radius||x>Math.max(ax,bx)+radius||y<Math.min(ay,by)-radius||y>Math.max(ay,by)+radius)continue;
      const dx=bx-ax,dy=by-ay;
      const t=clamp(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy),0,1);
      if(Math.hypot(x-ax-dx*t,y-ay-dy*t)<radius)return true;
    }
    return false;
  }
  const trees=[];
  function tree(x,y,height,seed,type='gum'){
    const random=rnd(seed),g=random(),n=random(),w=height*(type==='pine'?.35:.46),tint=Math.floor(random()*3);
    return {depth:y,draw(c){
      const {poly,line,oval}=primitives(c);
      oval(x+height*.22,y+1.8,w*1.14,w*.41,'#57745d36',.15);
      line([[x,y],[x+.4,y-height*.58]],'#827f66',Math.max(.8,height*.055));
      if(type==='pine'){
        const palettes=[['#4b6c58','#69866a','#829775'],['#536f59','#76906f','#8d9f7a'],['#546e61','#698677','#879e88']];
        const shades=palettes[tint];
        for(let k=0;k<3;k++){const oy=y-height*(.11+k*.19),ww=w*(1-k*.19),tx=x+g-.5,ty=oy-height*.46;
          poly([[tx,ty],[x+ww,oy],[x+ww*.18,oy+ww*.21],[x-ww,oy]],shades[k]);
          poly([[tx,ty],[x-ww,oy],[x+ww*.05,oy+ww*.18]],k===1?shades[1]:shades[Math.min(2,k+1)]);
        }
      }else{
        const tones=[['#657e69','#7e987a','#9eae89'],['#73876a','#8c9c77','#a6b58c'],['#687f70','#7e9884','#a2b49a']][tint];
        line([[x,y-height*.28],[x-w*.36,y-height*.6]],'#827f66',.8);
        for(const [dx,dh,r,col] of [[.22,.51,.82,0],[-.32,.57,.70,1],[.18,.73,.61,1],[-.15,.81,.60,2]]){
          const cx=x+dx*w,cy=y-height*dh,rw=w*r,rh=rw*(.77+.15*n);
          poly([[cx-rw,cy],[cx-rw*.77,cy-rh*.65],[cx-rw*.13,cy-rh],[cx+rw*.71,cy-rh*.7],[cx+rw,cy+rh*.06],[cx+rw*.53,cy+rh*.75],[cx-rw*.24,cy+rh*.84],[cx-rw*.78,cy+rh*.57]],tones[col]);
        }
      }
    }};
  }
  (()=>{const random=rnd(528);
    for(let i=0;i<2900;i++){
      const x=random()*1700-850,y=random()*800-400,dist=Math.abs(y-river(x)),r=half(x);
      if(dist<r+3||Math.abs(x-crossingX)<15&&dist<40||nearRoad(x,y,4.8))continue;
      if(Object.values(VILLAGES).some(v=>Math.abs(x-v.x)<91&&Math.abs(y-v.y)<48))continue;
      const woodland=(elevation(x,y)-(103-.022*x))>18?1.45:Math.sin(x/53)*Math.sin(y/28)*.70;
      if(dist<r+10&&random()>.3||woodland>.97&&random()>.25)
        trees.push(tree(x,y,6+random()*13,i+434,random()>.78?'pine':'gum'));
    }
    // Tree rows have permeable gaps at the inlet and drainage crossings.
    for(let i=0;i<126;i++){const x=-329+i*5.1+random()*3,y=river(x)+(i%4===0?1:-1)*(half(x)+4+random()*4);
      if(Math.abs(x-crossingX)>11&&Math.abs(x+196)>9&&Math.abs(x+55)>9)trees.push(tree(x,y,4+random()*5,i+62));
    }
  })();
  function building(x,y,w,d,h,style='shed') {
    return {depth:y+(w+d)*.43,draw(c){
      const {poly,line,oval,panel,p3,cube}=primitives(c),p=(u,v,z)=>p3(x,y,u,v,z);
      const ground=panel(x,y,w,d);
      poly([ground[1],ground[2],ground[3],[ground[3][0]+h*.52,ground[3][1]+h*.23],[ground[2][0]+h*.52,ground[2][1]+h*.23],[ground[1][0]+h*.52,ground[1][1]+h*.23]],'#6d79623b');
      const paint=style==='barn'?['#e2ddbd','#b5836a','#927769']:['#d5d3ba','#c5c5aa','#a1ac99'];
      cube(x,y,w,d,h,...paint);
      if(style==='cold'){
        const number=4;
        for(let i=0;i<number;i++){
          const a=i*w/number,b=(i+1)*w/number;
          poly([p(a,d,h),p(a,d,h+5.5),p(b,d,h)],'#adbaa9','#839185',.53);
          poly([p(a,0,h),p(a,d,h),p(a,d,h+5.5),p(a,0,h+5.5)],'#8fb0b0','#818e83',.55);
          poly([p(a,0,h+5.5),p(b,0,h),p(b,d,h),p(a,d,h+5.5)],i%2?'#d3d4c0':'#e0ddc5','#8b9789',.55);
          for(let v=2;v<d;v+=2.6)line([p(a,v,h+5.5),p(b,v,h)],'#98a292',.34);
        }
      }else{
        const peak=style==='barn'?6.5:4.2;
        const roof=style==='barn'?['#b86e56','#ce8a67']:style==='house'?['#929b88','#a5af9a']:['#b6b9a6','#cbd0b7'];
        poly([p(w,0,h),p(w,d/2,h+peak),p(w,d,h)],paint[1],'#838978',.6);
        poly([p(-1,-1,h),p(w+1,-1,h),p(w+1,d/2,h+peak),p(-1,d/2,h+peak)],roof[1],'#8b8f7e',.6);
        poly([p(-1,d/2,h+peak),p(w+1,d/2,h+peak),p(w+1,d+1,h),p(-1,d+1,h)],roof[0],'#868f7d',.6);
        for(let u=2;u<w;u+=2.5)line([p(u,d/2,h+peak),p(u,d+1,h)],'#7d867554',.5);
        if(style==='house')cube(x+w*.26,y+w*.14,3,2,3,'#aaa48e','#8e907c','#7c8577',h+3);
      }
      if(w>=22 && style!=='house'){
        for(let u=4;u<w-6;u+=12){
          const dh=style==='cold'?h*.69:h*.48,base=style==='cold'?0:h*.23;
          poly([p(u,d,base),p(u+7,d,base),p(u+7,d,base+dh),p(u,d,base+dh)],style==='cold'?'#849c99':'#718c88','#7a897a',.45);
          if(style==='cold')for(let z=2;z<dh;z+=2.1)line([p(u,d,z),p(u+7,d,z)],'#acb8a7',.44);
        }
      }else poly([p(w*.29,d,0),p(w*.57,d,0),p(w*.57,d,h*.6),p(w*.29,d,h*.6)],'#748675');
      for(let v=3;v<d-3;v+=6)poly([p(w,v,h*.46),p(w,v+3.5,h*.46),p(w,v+3.5,h*.73),p(w,v,h*.73)],'#718981');
      if(style==='cold'){
        const [a,b]=p(w*.8,d*.18,h+4);cube(a,b,6,5,2,'#d4d8c5','#a7b5a2','#8b9c8b');oval(a+.5,b+.2,1.8,.95,'#81948a');
      }
    }};
  }
  function vessel(x,y,r,h,clad='orange'){
    return {depth:y+r*.45,draw(c){
      const {poly,oval,line}=primitives(c),rx=r,ry=r*.46;
      const colors=clad==='orange'?['#ba825c','#dea379','#c28b65']:['#a0a99b','#c0c7b4','#98a592'];
      oval(x+h*.2,y+1,rx*1.1,ry,'#62715d4d');
      c.fillStyle=colors[0];c.beginPath();c.moveTo(x-rx,y-h);c.lineTo(x-rx,y);c.ellipse(x,y,rx,ry,0,Math.PI,0,true);
      c.lineTo(x+rx,y-h);c.closePath();c.fill();
      for(let k=1;k<=3;k++){c.beginPath();c.ellipse(x,y-h*k/4,rx,ry,0,0,Math.PI);c.strokeStyle='#7d78686e';c.lineWidth=.45;c.stroke()}
      for(let k=1;k<5;k++){const a=k*Math.PI/5;line([[x+rx*Math.cos(a),y+ry*Math.sin(a)],[x+rx*Math.cos(a),y+ry*Math.sin(a)-h]],colors[2],.55)}
      oval(x,y-h,rx,ry,colors[1]);oval(x,y-h-.5,1.5,.8,colors[0]);
      if(clad==='metal')poly([[x-rx,y-h],[x,y-h-3],[x+rx,y-h],[x,y-h+ry]],'#c0c7b2','#98a38f',.45);
    }};
  }
  function vehicle(x,y,w=8,color='#d6c49c'){
    return {depth:y+3,draw(c){
      const {cube,oval}=primitives(c);const [a,b]=iso(w*.7,0);
      cube(x,y,w*.67,4,3.4,color,'#b3b8a1','#909f90',1);
      cube(x+a,y+b,w*.30,3.8,2.9,'#c1caaa','#91aaa0','#7c9387',.8);
      oval(x-1,y+2.8,1,1.05,'#58685d');oval(x+w*.56,y+w*.30+1.7,1,1.05,'#58685d');
    }};
  }
  const deco=[],grounds={};
  const addTree=(x,y,h,seed,type)=>{if(!nearRoad(x,y,3))deco.push(tree(x,y,h,seed,type))};
  function campus(){
    const {x,y}=VILLAGES.factory;
    grounds.factory=c=>{
      const {poly,line,oval}=primitives(c);
      poly([[x-84,y-22],[x-24,y-48],[x+90,y-4],[x+24,y+45],[x-75,y+10]],'#c8cab5','#aab49d',.75);
      poly([[x-73,y-18],[x-26,y-38],[x+80,y+1],[x+26,y+34]],'#d4d0b9');
      line([[x-75,y-18],[x+15,y+31],[x+73,y+6]],'#a9ad98',2.1);
      for(let i=0;i<9;i++)line([[x-67+i*4.1,y+6+i*1.8],[x-70+i*4.1,y+8+i*1.8]],'#e9e7d0',.8);
      const pipe=PATHS.factory.map(([a,b])=>[x+a,y+b]);line(pipe,'#987958',2.5);line(pipe,'#dbc195',1.2);
      oval(x-63,y+5,1.5,.55,'#a6ae97');
    };
    deco.push(building(x-39,y-13,50,23,18,'cold'),building(x+42,y+4,26,15,11,'wash'),
      building(x-15,y-34,20,11,8),vessel(x+28,y-17,7,18),vessel(x+41,y-11,7,18),vessel(x+24,y-6,6,17),
      vehicle(x-56,y+1,10),vehicle(x+2,y+26,8,'#b9896e'));
    for(let i=0;i<7;i++)addTree(x-67+i*12,y+12+i*2.6,5+i%3,934+i);
  }
  function farm(){
    const {x,y}=VILLAGES.farm;
    grounds.farm=c=>{
      const {poly,line,panel,p3}=primitives(c);
      for(let block=0;block<3;block++){
        const bx=x-33+31*block,by=y-25+14*block;
        poly(panel(bx,by,33,43),['#b5ab79','#acac75','#9baf75'][block],'#8f9f79',.65);
        for(let row=1;row<32;row+=3.5){
          const a=p3(bx,by,row,1),b=p3(bx,by,row,42);
          line([a,b],'#8da06a',1.4);line([[a[0],a[1]-.7],[b[0],b[1]-.7]],block===0?'#d0bf88':'#b9c68b',.7);
          for(let v=3;v<43;v+=4.6){const [px,py]=p3(bx,by,row,v);line([[px-.6,py],[px,py-1.15],[px+.8,py-.6]],'#83985d',.48)}
        }
      }
      const pts=[[x+44,y+8],[x+61,y+18],[x+71,y+22],[x+83,y+35],[x+88,river(x+88)-half(x+88)]];
      line(pts,'#9ba580',3);line(pts,'#81a9a0',1.55);
      const take=[[x-64,y+32],[x-56,y+45],[x-63,river(x-63)-half(x-63)]];
      line(take,'#9fab8c',3);line(take,'#89b1a4',1.6);
      line([[x-51,y+25],[x-36,y+18],[x-5,y+33]],'#9ea182',2.1);
    };
    deco.push(building(x-61,y+20,9,7,5),building(x+29,y-40,29,17,13,'barn'),vessel(x+64,y-22,6,13,'metal'),vehicle(x-48,y+13,6,'#ceae61'));
    for(let i=0;i<9;i++)addTree(x-88+i*7,y-27-i*.9,7+i%3,744+i);
  }
  const pondPools=[];
  function fishery(){
    const {x,y}=VILLAGES.fishery;
    grounds.fishery=c=>{
      const {poly,line,panel,p3,oval}=primitives(c);
      for(const pool of pondPools){
        const [px,py,w,d]=pool;
        poly(panel(px,py,w,d),'#a6aa85','#92a080',1.1);
        const [ix,iy]=p3(px,py,2.8,2.8);
        poly(panel(ix,iy,w-5.6,d-5.6),'#82b4ad','#98beb1',.6);
        for(let i=5;i<w-5;i+=8)for(let j=5;j<d-4;j+=7.4){
          const [a,b]=p3(px,py,i,j);line([[a,b],[a+2.8,b+.18],[a+4.4,b]],'#c7dfc990',.58);}
        const side=panel(px,py,w,d);line([side[3],side[2],side[1]],'#939b7e',1.8);
      }
      const incoming=[[x-93,river(x-93)+half(x-93)],[x-95,y-38],[x-82,y-15],[x-56,y-25]];
      const outgoing=[[x+33,y+16],[x+63,y+12],[x+88,y+4],[x+99,river(x+99)+half(x+99)]];
      for(const pts of [incoming,outgoing]){line(pts,'#9fab8d',4.5);line(pts,'#79aaa6',2.9)}
      for(const [a,b] of [[-82,-15],[64,12]]){
        poly(panel(x+a,y+b,5,3,0),'#bda98e','#808b79',.6);line([[x+a-1,y+b],[x+a-1,y+b-3.5]],'#657d72',.9);
      }
      oval(x+47,y+27,2,1,'#a1a98f');
    };
    for(const [px,py,w,d] of [[-43,-33,43,27],[-76,-14,43,27],[3,-10,43,27],[-31,8,43,27]])pondPools.push([x+px,y+py,w,d]);
    deco.push(building(x+54,y-19,18,10,8),vessel(x+68,y-10,3.2,6,'metal'),vehicle(x+48,y+25));
    for(let i=0;i<8;i++)addTree(x-76+i*13,y+16+i*.9,5+i%3,440+i);
  }
  function forestry(){
    const {x,y}=VILLAGES.forest,random=rnd(871);
    grounds.forest=c=>{
      const {poly,line}=primitives(c);
      // Sparse hatching and trees allow the real ridge contours to remain visible.
      for(let j=0;j<8;j++){const px=x-38+j*6;line([[px,y-8],[px+8,y-14]],'#64815c5e',.65);}
      for(let j=0;j<4;j++)line([[x-25+j*.7,y+17+j*1.6],[x-12+j*.7,y+22+j*1.6]],'#9c8665',1.5);
    };
    for(let i=0;i<10;i++)for(let j=0;j<7;j++){
      const [a,b]=iso(i*6.6,j*8);const px=x+26+a+random()*2,py=y-28+b+random()*2;
      if(Math.abs(py-(y-1+(px-x)*.70))<5.5)continue;
      addTree(px,py,11+random()*9.5,200+i*13+j,'pine');
    }
    for(let i=0;i<22;i++){
      const px=x-70+i*5.4,py=river(px)-half(px)-4-random()*4;addTree(px,py,5+random()*6,i+887,'gum');
    }
    deco.push(vehicle(forestTrackPoint[0]+7,forestTrackPoint[1]-1.9,7,'#b9a479'));
  }
  campus();farm();fishery();forestry();
  for(const [x,y] of [[-45,-56],[-54,-62],[-56,75],[-43,78],[280,78],[-325,95]])
    deco.push(building(x,y,10,7,5.4,'house'));
  const items=[...trees,...deco].sort((a,b)=>a.depth-b.depth);
  function mount(canvas,options={}){
    const lang=options.lang==='en'?'en':'zh',sector=Object.hasOwn(VILLAGES,options.sector)?options.sector:'overview';
    const overview=sector==='overview',keys=Object.keys(overview?VILLAGES:FACILITIES[sector]);
    const ctx=canvas.getContext('2d'),back=document.createElement('canvas'),base=back.getContext('2d');
    const motion=window.matchMedia('(prefers-reduced-motion: reduce)');
    let w=0,h=0,dpr=1,scale=1,ox=0,oy=0,hour=13,paused=false,visible=true,dead=false,time=0,frame=0,last=null,rendered=null;
    let selected='',focus='',boxes=[],showSection=false;
    function location(k){if(overview){const v=VILLAGES[k];return [v.x,v.y]}return project(sector,k)}
    function display(k){if(overview)return VILLAGES[k][lang];const f=FACILITIES[sector][k];return f[lang==='en'?4:3]}
    function toScreen(x,y){return [ox+x*scale,oy+y*scale]}
    function transform(c){c.setTransform(dpr*scale,0,0,dpr*scale,dpr*ox,dpr*oy)}
    function resize(){
      if(dead)return;
      const box=canvas.getBoundingClientRect();w=box.width;h=box.height;if(w<=0||h<=0)return;
      dpr=Math.min(window.devicePixelRatio||1,2);canvas.width=back.width=Math.round(w*dpr);canvas.height=back.height=Math.round(h*dpr);
      const site=sector==='forest'?{x:145,y:-66}:VILLAGES[sector]||{x:0,y:-1};
      scale=overview?Math.min(w/571,h/336):Math.min(w/240,h/(sector==='forest'?188:156));
      ox=w*.5-site.x*scale;oy=h*.5-site.y*scale+(overview?2:1)*scale;
      transform(base);terrain(base,[(-ox/scale)-3,(-oy/scale)-3,((w-ox)/scale)+3,((h-oy)/scale)+3]);
      for(const f of Object.values(grounds))f(base);
      landscapeRoads(base);
      for(const obj of items){if(obj.depth<(0-oy)/scale-10||obj.depth>(h-oy)/scale+62)continue;obj.draw(base)}
      draw();
    }
    function flow(c){
      const {line,oval}=primitives(c);
      const sections=overview?[]:[sector];
      for(const k of sections){
        const n=VILLAGES[k],a=PATHS[k];
        const linepts=a.map(([x,y])=>[n.x+x,n.y+y]);
        const col=k==='factory'?'#bc713c':k==='forest'?'#547452':'#397e83';
        let from=0,to=linepts.length-1;
        const index=keys.indexOf(selected);
        if(index===0)to=Math.ceil(to/2);else if(index===2)from=Math.floor(to/2);
        const leg=linepts.slice(from,to+1);
        c.save();line(leg,'#fff5d1a8',2.6);c.lineDashOffset=-(time*.008)%9;
        line(leg,col,1.15,[3,3]);c.restore();
        const dist=[0];for(let i=1;i<leg.length;i++)dist.push(dist[i-1]+Math.hypot(leg[i][0]-leg[i-1][0],leg[i][1]-leg[i-1][1]));
        const total=dist[dist.length-1];if(total<=0)continue;
        for(let i=0;i<3;i++){
          const d=(time*.009+i*total/3)%total,j=dist.findIndex((v,l)=>l>0&&v>=d),t=(d-dist[j-1])/(dist[j]-dist[j-1]);
          const x=leg[j-1][0]+(leg[j][0]-leg[j-1][0])*t,y=leg[j-1][1]+(leg[j][1]-leg[j-1][1])*t;
          oval(x,y,1.75,1.3,'#fff7d5');oval(x,y,1, .76,col);
        }
      }
      // Slow water glints, fish and bird silhouettes mark processes, never instrument readings.
      for(let i=0;i<45;i++){
        const x=(i*52.1+time*.0065)%1450-725,y=river(x)+Math.sin(i*4.7)*half(x)*.67;
        line([[x,y],[x+3.5,y+.2],[x+5.5,y]],'#d3e9d3bd',.72);
      }
      if(overview||sector==='fishery'){
        for(let i=0;i<6;i++){
          const pool=pondPools[i%4],a=time*.00037+i*2.3;
          const [u,v]=iso(pool[2]*(.51+.2*Math.sin(a)),pool[3]*(.53+.22*Math.cos(a)));
          const x=pool[0]+u,y=pool[1]+v,sign=Math.cos(a)>=0?1:-1;
          oval(x,y,1.65,.65,'#567f77',.14*sign);line([[x-sign,y],[x-2.7*sign,y-.6],[x-2.6*sign,y+.65],[x-sign,y]],'#567f77',.55);
          if(i%2===0){const t=.5+.5*Math.sin(a);c.beginPath();c.ellipse(x,y,3.6+t*2.4,1+t*.8,0,.2,3.05);c.strokeStyle='#bbd9c7aa';c.lineWidth=.45;c.stroke()}
        }
      }
      if(!overview && sector==='farm'){
        const n=VILLAGES.farm,ax=n.x-64,ay=n.y+32,r=2.1,a=time*.001;
        c.save();c.translate(ax,ay-3.5);c.rotate(a);
        for(let i=0;i<3;i++){c.rotate(Math.PI*2/3);line([[0,0],[r,0]],'#486e69',.75)}
        c.restore();
      }
      if(overview||sector==='forest'){
        const n=VILLAGES.forest;
        for(let i=0;i<3;i++){const a=time*.00022+i*.9,x=n.x-30+i*16+Math.sin(a)*7,y=n.y-42-i*1.8+Math.cos(a)*2;
          line([[x-2.3,y-.8],[x,y+.3],[x+2,y-1.1]],'#697e68',.67);}
      }
    }
    function round(c,x,y,bw,bh,r){
      c.beginPath();c.moveTo(x+r,y);c.arcTo(x+bw,y,x+bw,y+bh,r);c.arcTo(x+bw,y+bh,x,y+bh,r);
      c.arcTo(x,y+bh,x,y,r);c.arcTo(x,y,x+bw,y,r);c.closePath();
    }
    function geographyLabels(){
      const occupied=[];
      if(!overview)return occupied;
      const en=lang==='en',font=w<410?10.3:11.6;
      ctx.save();ctx.font='600 '+font+'px system-ui, sans-serif';ctx.textBaseline='middle';
      // The scale uses the same interval as the marching triangles.
      const key=en?'5 m contours':'等高距 5 m',kw=Math.ceil(ctx.measureText(key).width)+33;
      const drawKey=()=>{
        round(ctx,6,6,kw,22,4);ctx.fillStyle='#f6f2dded';ctx.fill();ctx.strokeStyle='#8e927b';ctx.lineWidth=.7;ctx.stroke();
        const {line}=primitives(ctx);for(let i=0;i<3;i++)line([[11,15+i*2.1],[14,12+i*2.1],[20,12+i*2.1]],i===1?'#766e4e':'#a69970',.95);
        ctx.fillStyle='#45543f';ctx.fillText(key,25,17);occupied.push([6,6,kw,22]);
      };
      drawKey();
      // The flow arrow is drawn in plan on the channel itself, not along the
      // edge of the frame; a contrasting halo keeps it legible on a small map.
      const {line}=primitives(ctx),x=34;
      const a=toScreen(x,river(x)),b=toScreen(x+29,river(x+29));
      const dir=Math.atan2(b[1]-a[1],b[0]-a[0]);
      ctx.save();ctx.translate(a[0],a[1]);ctx.rotate(dir);
      const len=Math.hypot(b[0]-a[0],b[1]-a[1]);line([[0,0],[len,0]],'#e3f3dd',2.4);
      line([[len-4.7,-3.2],[len,0],[len-4.7,3.2]],'#e3f3dd',2.1);ctx.restore();
      if(w>=435){
        ctx.font='650 '+font+'px system-ui, sans-serif';ctx.fillStyle='#eef9e9';ctx.strokeStyle='#477d79';ctx.lineWidth=2.6;
        const label=en?'Downstream':'下游',p=toScreen(32,river(32));
        ctx.textAlign='right';ctx.strokeText(label,p[0]-4,p[1]+.2);ctx.fillText(label,p[0]-4,p[1]+.2);ctx.textAlign='left';
      }
      if(w>=500){
        const spot=(pt,name,above=false)=>{
          const [sx,sy]=toScreen(...pt),text=name+' '+Math.round(elevation(...pt))+' m';
          const tw=ctx.measureText(text).width,xt=sx+5,yt=sy+(above?-5:4);
          ctx.fillStyle='#4e634c';ctx.beginPath();ctx.arc(sx,sy,2.2,0,Math.PI*2);ctx.fill();
          ctx.strokeStyle='#f6f2db';ctx.lineWidth=3.4;ctx.strokeText(text,xt,yt);ctx.fillText(text,xt,yt);
          occupied.push([sx-2,yt-8,tw+9,16]);
        };
        spot([sectionX,crestY],en?'Ridge':'山脊',true);
        spot([-112,river(-112)],en?'River':'河面');
      }
      if(showSection){
        const a=toScreen(...sectionEnds[0]),b=toScreen(...sectionEnds[1]);
        line([a,b],'#f9f0d4',2.9);line([a,b],'#643f4b',1.2,[4,3]);
        for(const [idx,[x,y]] of [a,b].entries()){
          ctx.beginPath();ctx.arc(x,y,7.1,0,Math.PI*2);ctx.fillStyle='#644652';ctx.fill();
          ctx.textAlign='center';ctx.font='bold 10px system-ui, sans-serif';ctx.fillStyle='#fff9dc';ctx.fillText(idx?'B':'A',x,y+.2);
          occupied.push([x-8,y-8,16,16]);
        }
      }
      ctx.restore();return occupied;
    }
    function labels(){
      boxes=[];
      const fontSize=w<380?11:12.5;
      ctx.font='600 '+fontSize+'px system-ui, "PingFang SC", "Microsoft YaHei", sans-serif';ctx.textBaseline='middle';
      const occupied=geographyLabels(),seq=keys.slice().sort((a,b)=>Number(a===selected)-Number(b===selected));
      for(const k of seq){
        const anchor=toScreen(...location(k)),[ax,ay]=anchor,col=VILLAGES[overview?k:sector].color,active=selected===k||focus===k;
        const name=display(k),bw=Math.ceil(ctx.measureText(name).width)+25,bh=overview?26:25;
        const offset=overview?Math.min(44,35*scale):16;
        const x=clamp(ax-bw/2,4,Math.max(4,w-bw-4));
        const above=overview?k==='farm'||k==='forest':k!=='drain'&&k!=='outlet'&&k!=='track'&&k!=='wash';
        const yc=above?ay-offset-bh:ay+offset;
        const pos=[[x,yc],[x,ay+offset],[x,ay-offset-bh-15],[ax+9,ay-7],[ax-bw-9,ay-7],[x,ay+offset+20]];
        let best,smallest=Infinity;
        for(const [lx,ly] of pos){
          const nx=clamp(lx,4,Math.max(4,w-bw-4)),ny=clamp(ly,4,Math.max(4,h-bh-4));
          const overlap=occupied.reduce((n,b)=>n+Math.max(0,Math.min(nx+bw,b[0]+b[2]+3)-Math.max(nx,b[0]-3))*Math.max(0,Math.min(ny+bh,b[1]+b[3]+3)-Math.max(ny,b[1]-3)),0);
          if(overlap<smallest){smallest=overlap;best=[nx,ny]}if(!overlap)break;
        }
        const [lx,ly]=best;occupied.push([lx,ly,bw,bh]);
        const px=clamp(ax,lx+4,lx+bw-4),py=clamp(ay,ly+3,ly+bh-3);
        ctx.strokeStyle='#485b4bdd';ctx.lineWidth=1.15;ctx.beginPath();ctx.moveTo(ax,ay);ctx.lineTo(px,py);ctx.stroke();
        ctx.beginPath();ctx.arc(ax,ay,active?4:3,0,Math.PI*2);ctx.fillStyle=col;ctx.fill();ctx.strokeStyle='#f2f2dc';ctx.lineWidth=1;ctx.stroke();
        ctx.save();ctx.shadowColor='#42513b31';ctx.shadowBlur=4;ctx.shadowOffsetY=1.5;
        round(ctx,lx,ly,bw,bh,4.5);ctx.fillStyle=active?'#294e3c':'#f8f6e9';ctx.fill();ctx.restore();
        round(ctx,lx,ly,bw,bh,4.5);ctx.strokeStyle=active?'#294e3c':'#899781';ctx.lineWidth=.85;ctx.stroke();
        ctx.fillStyle=active?'#ecc686':col;ctx.fillRect(lx+9,ly+bh*.5-2,4,4);
        ctx.fillStyle=active?'#fffbed':'#344f3f';ctx.fillText(name,lx+18,ly+bh*.5+.25);
        boxes.push({k,x:lx,y:ly,w:bw,h:bh,ax,ay});
      }
    }
    function draw(){
      if(dead||!w||!h)return;
      ctx.setTransform(1,0,0,1,0,0);ctx.drawImage(back,0,0);transform(ctx);flow(ctx);
      ctx.setTransform(dpr,0,0,dpr,0,0);
      const daylight=Math.max(0,Math.sin(Math.PI*(hour-6)/13.5));
      if(daylight<.75){
        ctx.fillStyle=hour<7||hour>=19?'rgba(46,71,92,'+((.76-daylight)*.31)+')':'rgba(199,146,80,'+((.76-daylight)*.20)+')';
        ctx.fillRect(0,0,w,h);
        if(hour>=18||hour<6.5){
          ctx.fillStyle='#ffe4a4';const sites=overview?Object.values(VILLAGES):[VILLAGES[sector]];
          for(const v of sites){const [a,b]=toScreen(v.x+8,v.y+10);ctx.fillRect(a,b,2.2*scale,1*scale)}
        }
      }
      labels();
    }
    function tick(now){
      frame=0;if(dead||paused||motion.matches||document.hidden||!visible){last=null;return}
      if(last!==null)time+=Math.min(now-last,100);last=now;
      if(rendered===null||now-rendered>=64){draw();rendered=now}
      frame=requestAnimationFrame(tick);
    }
    function schedule(){
      cancelAnimationFrame(frame);frame=0;last=null;
      if(!dead&&!paused&&!motion.matches&&!document.hidden&&visible)frame=requestAnimationFrame(tick);
    }
    function find(e){
      const r=canvas.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;
      const ordered=boxes.slice().reverse();
      for(const b of ordered)if(x>=b.x-3&&x<=b.x+b.w+3&&y>=b.y-4&&y<=b.y+b.h+4)return b.k;
      let nearest=null,score=Infinity;
      for(const b of ordered){const dx=x-b.ax,dy=y-b.ay;const d=Math.hypot(dx/(overview?1.2:1),dy);
        if(d<score&&d<Math.max(15,(overview?38:13)*scale)){score=d;nearest=b.k}}
      return nearest;
    }
    function activate(k){if(!keys.includes(k))return;selected=k;focus='';draw();options.onSelect?.(k)}
    const click=e=>activate(find(e));
    const hover=e=>{const k=find(e)||'';canvas.style.cursor=k?'pointer':'default';if(k!==focus){focus=k;draw()}};
    const leave=()=>{if(focus){focus='';draw()}};
    function keypress(e){
      if(['ArrowRight','ArrowDown','ArrowLeft','ArrowUp'].includes(e.key)){
        e.preventDefault();const n=keys.indexOf(focus||selected);
        focus=keys[n===-1?0:(n+(e.key==='ArrowRight'||e.key==='ArrowDown'?1:keys.length-1))%keys.length];draw();
      }else if(e.key==='Enter'||e.key===' '){e.preventDefault();activate(focus||selected||keys[0])}
    }
    const observer=new ResizeObserver(resize);observer.observe(canvas);
    const observer2=typeof IntersectionObserver==='undefined'?null:new IntersectionObserver(entries=>{visible=entries[0]?.isIntersecting??true;schedule()});observer2?.observe(canvas);
    canvas.addEventListener('click',click);canvas.addEventListener('pointermove',hover);canvas.addEventListener('pointerleave',leave);canvas.addEventListener('keydown',keypress);canvas.addEventListener('blur',leave);
    document.addEventListener('visibilitychange',schedule);motion.addEventListener('change',schedule);
    resize();schedule();
    return {
      setSection(value){showSection=!!value;draw()},
      setTime(value){const t=Number(value);if(Number.isFinite(t)){hour=clamp(t,0,23.99);draw()}},
      setActive(k){selected=keys.includes(k)?k:'';draw()},
      setPaused(v){paused=!!v;schedule();draw()},
      destroy(){dead=true;schedule();observer.disconnect();observer2?.disconnect();
        canvas.removeEventListener('click',click);canvas.removeEventListener('pointermove',hover);canvas.removeEventListener('pointerleave',leave);
        canvas.removeEventListener('keydown',keypress);canvas.removeEventListener('blur',leave);
        document.removeEventListener('visibilitychange',schedule);motion.removeEventListener('change',schedule);}
    };
  }
  if(typeof window!=='undefined')window.WatershedScene={mount,section};
  if(typeof module!=='undefined'&&module.exports)module.exports={
    elevation,river,riverSlope,half,bridge,tangent,normal,section,sectionEnds,crossing,
    roads:{northApproach,southApproach,farmLane,southRoad,factoryLane,fishLane,track},swale,
    villages:VILLAGES,facilities:FACILITIES,pondPools,iso,project
  };
})();
