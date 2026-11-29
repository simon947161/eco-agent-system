/* ClimateOS original isometric watershed illustration. No source art, map tiles or external libraries.
   WatershedScene.mount(canvas, { sector, lang, onSelect }) → {setTime, setActive, setPaused, destroy}. */
(() => {
  'use strict';
  const VILLAGES = {
    factory: {x:-177,y:-76,zh:'冷热联供工厂',en:'Thermal works',color:'#946749'},
    farm:    {x:133,y:-90,zh:'灌溉农场',en:'Irrigation farm',color:'#6f8645'},
    fishery: {x:-158,y:96,zh:'淡水鱼塘',en:'Fish ponds',color:'#347e8b'},
    forest:  {x:168,y:105,zh:'河岸林场',en:'Riparian forest',color:'#477b61'}
  };
  const FACILITIES = {
    factory:{cold:[-26,10,-18,'制冷车间','Cold store'],tank:[32,-12,-20,'储热罐','Heat store'],wash:[48,22,-11,'清洗车间','Wash house']},
    farm:{intake:[-64,32,-5,'取水泵站','Intake pump'],field:[2,-4,0,'灌溉田块','Crop field'],drain:[60,21,-1,'排水沟','Drain']},
    fishery:{inlet:[-82,-15,0,'进水口','Inlet'],pond:[-2,-5,0,'养殖塘','Fish pond'],outlet:[64,12,0,'出水口','Outlet']},
    forest:{stand:[32,18,-13,'林分','Tree stand'],track:[-7,-2,0,'林道','Forest track'],buffer:[-64,-51,-8,'河岸缓冲带','River buffer']}
  };
  const PATHS = {
    factory:[[-26,12],[-13,19],[8,7],[26,-5],[32,-12],[41,-5],[34,1],[53,12],[48,22]],
    farm:[[-64,32],[-48,23],[-42,13],[-10,0],[2,-4],[16,-3],[39,9],[60,21]],
    fishery:[[-82,-15],[-57,-27],[-32,-10],[-2,-5],[23,8],[44,20],[64,12]],
    forest:[[32,18],[16,12],[-7,-2],[-14,-16],[-35,-21],[-48,-39],[-64,-51]]
  };
  const iso=(u,v,z=0)=>[(u-v)*.87,(u+v)*.43-z];
  const rnd=seed=>()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  const river=x=>11+.085*x+12*Math.sin(x/70)+8*Math.sin(x/134+.9);
  const half=x=>13.5+2.8*Math.cos(x/99+.2);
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
  function terrain(c){
    const {poly,line,oval}=primitives(c),random=rnd(981),tones=['#b9c6a6','#bdc8a6','#b3c5a4','#c1cba8','#c7cda9','#bfccad','#b7c5a9'];
    c.fillStyle='#c4cdad';c.fillRect(-1300,-850,2600,1700);
    const vertices=new Map();
    function vertex(i,j){
      const key=i+','+j;if(!vertices.has(key))vertices.set(key,[i*67+random()*31,j*55+random()*29]);return vertices.get(key);
    }
    for(let j=-11;j<11;j++)for(let i=-15;i<15;i++){
      const a=vertex(i,j),b=vertex(i+1,j),d=vertex(i,j+1),e=vertex(i+1,j+1);
      poly([a,b,d],tones[Math.floor(random()*tones.length)]);poly([d,b,e],tones[Math.floor(random()*tones.length)]);
    }
    // Bent contour lines follow valley slopes rather than a uniform ground grid.
    for(let band=-32;band<32;band++){
      const pts=[];for(let x=-1050;x<=1050;x+=9)pts.push([x,river(x)+band*12+Math.sin(x/84+band*.18)*7+Math.sin(x/166+band*.5)*4]);
      line(pts,'#758b6645',band%5===0?.62:.34);
    }
    for(let i=0;i<9300;i++){
      const x=random()*1900-950,y=random()*980-490,l=random()*3.8+.4;
      line([[x,y],[x+l,y-l*.16]],random()>.43?'#798b6b55':'#f7ebbb81',.55);
    }
    const upper=[],lower=[];
    for(let x=-1200;x<=1200;x+=6){upper.push([x,river(x)-half(x)]);lower.push([x,river(x)+half(x)])}
    const bankTop=upper.map(([x,y])=>[x,y-1.4]),bankBase=lower.map(([x,y])=>[x,y+2.4]);
    poly([...bankTop,...bankBase.slice().reverse()],'#c2b893','#a3b190',.9);
    poly([...upper,...lower.slice().reverse()],'#74a8a7');
    for(let k=0;k<6;k++){
      const pts=[];for(let x=-1100;x<1100;x+=6)pts.push([x,river(x)+half(x)*(-.92+k*.37)+Math.sin(x/17+k)*1.7]);
      line(pts,k===5?'#adcfc0':'#5a969860',k===5?.88:.65);
    }
    const water=()=>{const x=random()*2000-1000;return [x,river(x)+(random()*1.75-.875)*half(x)]};
    for(let i=0;i<1500;i++){const [x,y]=water(),w=random()*5+.6;line([[x,y],[x+w,y+.1*w]],random()>.42?'#c2dfca8c':'#60959690',.53)}
    for(let i=0;i<520;i++){const x=random()*1400-700,y=river(x)+(random()>.5?1:-1)*(half(x)+random()*1.9);
      oval(x,y,.7+random()*1.4,.4+random()*.5,random()>.45?'#c7c5a0':'#829b88');}
  }
  function road(c,pts,width,main=false){
    const {line}=primitives(c);line(pts,main?'#9aa18c':'#abb397',width+2.1);
    line(pts,main?'#d4d0b7':'#d3c8a9',width);
    if(main)line(pts,'#ede6cb',.6,[3.5,6]);
  }
  const bX=-18;
  function landscapeRoads(c){
    const {line,poly}=primitives(c);
    road(c,[[-900,-80],[-450,-70],[-312,-55],[-214,-27],[-110,-45],[-58,-43],[bX,-21],[45,-48],[116,-59],[195,-56],[290,-31],[560,-40],[850,0]],6.6,true);
    road(c,[[bX,-22],[bX+4,-2],[bX+12,37],[60,71],[112,80],[156,101],[230,145],[420,149],[700,182]],5.4,true);
    road(c,[[52,69],[-20,96],[-61,117],[-117,136],[-194,131],[-330,153],[-720,201]],4.6);
    const r=river(bX);const span=[[bX+2,r-20],[bX+12,r+19]];
    line(span,'#757f72',9.1);line(span,'#c1b398',6.2);
    for(let i=0;i<11;i++){const f=i/10,x=bX+2+10*f,y=r-20+39*f;line([[x-3.1,y+.75],[x+3.1,y-.75]],'#957f67',.6)}
    for(const side of [-1,1]){const p=span.map(([x,y])=>[x+side*4,y-1]);
      line(p,'#596f69',.7);
      for(let i=0;i<5;i++){const f=i/4,x=p[0][0]+10*f,y=p[0][1]+39*f;line([[x,y],[x,y-2.6]],'#68776c',.8)}
      line(p.map(([x,y])=>[x,y-2.6]),'#828a78',1);}
    // Gravel paths feed individual sites from the shared road.
    road(c,[[-206,-30],[-184,-48],[-150,-52]],3);
    road(c,[[128,-58],[97,-73],[78,-60]],3);
    road(c,[[-144,134],[-127,119],[-113,115]],2.6);
    poly([[53,66],[56,66],[56,60],[54,59]],'#a2967b');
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
      if(dist<r+3||Math.abs(x-bX)<15&&dist<40)continue;
      if(Object.values(VILLAGES).some(v=>Math.abs(x-v.x)<91&&Math.abs(y-v.y)<48))continue;
      const woodland=Math.sin(x/53)*Math.sin(y/28)+Math.sin((x+y)/43)*.55;
      if(dist<r+10&&random()>.3||woodland>.97&&random()>.25)
        trees.push(tree(x,y,6+random()*13,i+434,random()>.78?'pine':'gum'));
    }
    // Tree rows have permeable gaps at the inlet and drainage crossings.
    for(let i=0;i<26;i++){const x=92+i*5.3,y=river(x)+half(x)+5+random()*7;trees.push(tree(x,y,8+random()*7,i+62))}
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
  const addTree=(x,y,h,seed,type)=>deco.push(tree(x,y,h,seed,type));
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
      const pts=[[x+44,y+8],[x+61,y+18],[x+71,y+16],[x+77,y+29],[x+88,river(x+88)-half(x+88)]];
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
      poly([[x-16,y-26],[x+45,y-44],[x+92,y-6],[x+23,y+56],[x-44,y+21]],'#a1b28e','#94a782',.65);
      road(c,[[x-82,y-32],[x-46,y-23],[x-33,y-11],[x-7,y-2],[x+19,y+15],[x+31,y+32],[x+53,y+44]],3.2);
      for(let j=0;j<4;j++)line([[x-25+j*.7,y+17+j*1.6],[x-12+j*.7,y+22+j*1.6]],'#9c8665',1.5);
    };
    for(let i=0;i<10;i++)for(let j=0;j<7;j++){
      const [a,b]=iso(i*6.6,j*8);const px=x+26+a+random()*2,py=y-28+b+random()*2;
      if(Math.abs(py-(y-1+(px-x)*.70))<5.5)continue;
      addTree(px,py,11+random()*9.5,200+i*13+j,'pine');
    }
    for(let i=0;i<22;i++){
      const px=x-87+i*4.7,py=river(px)+half(px)+7+random()*9;addTree(px,py,7+random()*10,i+887,'gum');
    }
    deco.push(building(x-28,y+14,13,7,5,'house'),vehicle(x-17,y+7,7,'#b9a479'));
  }
  campus();farm();fishery();forestry();
  for(const [x,y] of [[-14,-68],[9,-66],[22,-54],[-27,-83],[51,104],[68,117],[77,101],[-321,6],[-347,-7]])
    deco.push(building(x,y,12,8,6.5,'house'));
  const items=[...trees,...deco].sort((a,b)=>a.depth-b.depth);
  function mount(canvas,options={}){
    const lang=options.lang==='en'?'en':'zh',sector=Object.hasOwn(VILLAGES,options.sector)?options.sector:'overview';
    const overview=sector==='overview',keys=Object.keys(overview?VILLAGES:FACILITIES[sector]);
    const ctx=canvas.getContext('2d'),back=document.createElement('canvas'),base=back.getContext('2d');
    const motion=window.matchMedia('(prefers-reduced-motion: reduce)');
    let w=0,h=0,dpr=1,scale=1,ox=0,oy=0,hour=13,paused=false,visible=true,dead=false,time=0,frame=0,last=null,rendered=null;
    let selected='',focus='',boxes=[];
    function location(k){if(overview){const v=VILLAGES[k];return [v.x,v.y]}return project(sector,k)}
    function display(k){if(overview)return VILLAGES[k][lang];const f=FACILITIES[sector][k];return f[lang==='en'?4:3]}
    function toScreen(x,y){return [ox+x*scale,oy+y*scale]}
    function transform(c){c.setTransform(dpr*scale,0,0,dpr*scale,dpr*ox,dpr*oy)}
    function resize(){
      if(dead)return;
      const box=canvas.getBoundingClientRect();w=box.width;h=box.height;if(w<=0||h<=0)return;
      dpr=Math.min(window.devicePixelRatio||1,2);canvas.width=back.width=Math.round(w*dpr);canvas.height=back.height=Math.round(h*dpr);
      const site=VILLAGES[sector]||{x:0,y:0};
      scale=overview?Math.min(w/571,h/298):Math.min(w/236,h/135);
      ox=w*.5-site.x*scale;oy=h*.5-site.y*scale+(overview?2:1)*scale;
      transform(base);terrain(base);landscapeRoads(base);
      for(const f of Object.values(grounds))f(base);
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
    function labels(){
      boxes=[];
      const fontSize=w<380?11:12.5;
      ctx.font='600 '+fontSize+'px system-ui, "PingFang SC", "Microsoft YaHei", sans-serif';ctx.textBaseline='middle';
      const occupied=[],seq=keys.slice().sort((a,b)=>Number(a===selected)-Number(b===selected));
      for(const k of seq){
        const anchor=toScreen(...location(k)),[ax,ay]=anchor,col=VILLAGES[overview?k:sector].color,active=selected===k||focus===k;
        const name=display(k),bw=Math.ceil(ctx.measureText(name).width)+25,bh=overview?26:25;
        const offset=overview?Math.min(44,35*scale):16;
        const x=clamp(ax-bw/2,4,Math.max(4,w-bw-4));
        const above=overview?k==='farm'||k==='factory':k!=='drain'&&k!=='outlet'&&k!=='track'&&k!=='wash';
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
      setTime(value){const t=Number(value);if(Number.isFinite(t)){hour=clamp(t,0,23.99);draw()}},
      setActive(k){selected=keys.includes(k)?k:'';draw()},
      setPaused(v){paused=!!v;schedule();draw()},
      destroy(){dead=true;schedule();observer.disconnect();observer2?.disconnect();
        canvas.removeEventListener('click',click);canvas.removeEventListener('pointermove',hover);canvas.removeEventListener('pointerleave',leave);
        canvas.removeEventListener('keydown',keypress);canvas.removeEventListener('blur',leave);
        document.removeEventListener('visibilitychange',schedule);motion.removeEventListener('change',schedule);}
    };
  }
  window.WatershedScene={mount};
})();
