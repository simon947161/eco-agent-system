(() => {
'use strict';
const url=new URL(location.href), pathname=url.pathname, queryLang=url.searchParams.get('lang');
const en=queryLang==='en'||(queryLang!=='zh'&&/^\/(english(?:\.html)?|en)\/?$/.test(pathname));
const lang=en?'en':'zh', t=(zh,english)=>en?english:zh, phrase=pair=>pair[en?1:0];
document.documentElement.lang=en?'en':'zh-CN';
const ids=['factory','farm','fishery','forest'], routeId=(pathname.match(/\/places\/(factory|farm|fishery|forest)(?:\/|$)/)||[])[1], notebook=/\/notebook(?:\/|$)/.test(pathname);
const given=url.searchParams.get('sector'), sector=routeId||(ids.includes(given)?given:'factory');
const $=q=>document.querySelector(q), $$=q=>[...document.querySelectorAll(q)];
const safe=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const format=n=>Number.isFinite(n)?new Intl.NumberFormat(en?'en-AU':'zh-CN',{maximumFractionDigits:2}).format(n):'—';
function link(path,extra={},chosen=lang){
 const u=new URL(path,location.origin);
 for(const [k,v] of Object.entries(extra))if(v)u.searchParams.set(k,v);
 if(chosen==='en')u.searchParams.set('lang','en');
 return u.pathname+u.search;
}
const diagrams={
 factory:'<path d="M3 20V10l6 3V9l6 3V5h3l2 15z"/><path d="M7 16h1m4 0h1m4 0h1"/>',
 farm:'<path d="M4 20c2-8 6-11 15-14M12 10C8 11 4 8 3 4c5-1 9 1 9 6zm0 2c1-6 4-9 9-9 1 6-3 10-9 9z"/><path d="M2 20c6-3 12-3 20 0"/>',
 fishery:'<path d="M4 12c5-7 11-7 15 0-4 7-10 7-15 0zm0 0-3-4v8z"/><circle cx="14" cy="11" r=".9"/>',
 forest:'<path d="m9 3-5 7h2l-4 6h6v5m1-5h6l-4-6h2zm8 0h5l-4-6h2l-4-6-3 4m4 9v5"/>',
 map:'<path d="m2 5 6-2 8 3 6-2v15l-6 2-8-3-6 2zm6-2v15m8-12v15"/>',
 pin:'<path d="M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 1 1 14 0z"/><circle cx="12" cy="10" r="2.2"/>',
 book:'<path d="M4 4h14a2 2 0 0 1 2 2v14H6a2 2 0 0 1-2-2zM7 16h13M8 8h8"/>',
 arrow:'<path d="m9 5 7 7-7 7"/>',back:'<path d="m15 5-7 7 7 7"/>',
 chart:'<path d="M3 3v17h19M7 14l4-5 4 3 6-7"/>',
 weather:'<path d="M5 18a4 4 0 0 1 0-8 6 6 0 0 1 11-1 4.5 4.5 0 1 1 2 9z"/>',
 layers:'<path d="m2 8 10-5 10 5-10 5zM3 12l9 5 9-5M3 16l9 5 9-5"/>'
};
const icon=id=>'<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+(diagrams[id]||diagrams.map)+'</svg>';
const branding='<svg viewBox="0 0 36 36" fill="none" aria-hidden="true"><circle cx="18" cy="18" r="17" fill="#28594c"/><path d="M6 15c4-6 7-6 12-2s8 4 12-2M5 21c5-6 8-6 13-2s9 4 13-2M9 26c4-4 7-3 11 0s7 2 9-1" stroke="#ecf0d8" stroke-width="1.8" stroke-linecap="round"/></svg>';
const catalog={
 factory:{title:['食品工厂','Food factory'],color:'#9a522f',wash:'#f1dec9',subtitle:['冷库、储热与清洗','Cooling, storage & washing'],intro:['跟着同一批食品，从冷库走到清洗线，看看两个班次怎样用热。','Follow one batch from the cold store to the wash room and compare two shifts.'],obj:{
 cold:[['生产冷库','Cold store'],['冷库把食品的热移到库外。电表能说明设备用电，热端还需要温度和流量。','A cold store moves heat out of food. Its meter gives power; the hot side also needs temperature and flow.'],['原料与制冷供电','Incoming food and electricity'],['冷凝器或潜在用热方','Condenser or potential heat user']],
 tank:[['储热罐','Heat tank'],['白天的热可能留给晚班。容量、散热和实际取水一起决定能用多少。','Heat could be held for a later shift. Capacity, standing losses and draw-off determine how much is useful.'],['可利用的冷凝热','Recoverable condenser heat'],['清洗班次','Wash shift']],
 wash:[['清洗车间','Wash room'],['清洗要在指定时间获得足量热水，锅炉表覆盖的用途可能多于这一条线。','Cleaning needs enough hot water at the required time. A boiler meter may cover several uses.'],['进水、储罐和锅炉','Incoming water, tank and boiler'],['用过的清洗水','Spent wash water']]},
 phases:[['夜间保冷，留意基础负荷。','Night cooling keeps the store at its set point.'],['生产班开工，留意冷库负荷。','The production shift starts; watch the cooling load.'],['生产继续，记录可用热与需求的时差。','Production continues; compare heat availability with demand.'],['晚班清洗，检查实际取水时刻。','The wash shift draws hot water; check when it is needed.']]},
 farm:{title:['灌溉农场','Irrigated farm'],color:'#567341',wash:'#e4edd4',subtitle:['取水、田块与回流','Intake, fields & return flows'],intro:['从进水口穿过田块，沿着灌溉水走一遍。','Trace irrigation water from the intake, through a field and towards the drain.'],obj:{
 intake:[['取水口','Water intake'],['取水泵抬升来水。记录实际抽水量，可以与电费、班次对照。','The pump lifts incoming water. Measured volumes can be compared with bills and shifts.'],['河流、水库或供水渠','River, storage or supply channel'],['灌溉田块','Irrigated field']],
 field:[['灌溉田块','Field'],['分区灌溉的时间与土壤状态共同决定什么时候值得补水。','Irrigation timing and observed soil conditions help explain when water is needed.'],['水泵与支渠','Pump and supply ditch'],['作物、土壤和排水沟','Crop, soil and drain']],
 drain:[['排水沟','Return drain'],['回流水是另一次观测。取水表和回流水表的数值不能当成两次取水。','Return flow needs a separate observation. Intake and return readings describe different parts of one flow.'],['田块排水','Field drainage'],['下游渠道或河段','Downstream channel or reach']]},
 phases:[['夜间检查管线与渗漏。','Look for overnight flow and leaks.'],['早晨查看田间湿度，安排灌溉。','Inspect soil moisture and plan irrigation.'],['午后核对实际取水和泵运行。','Check actual afternoon intake and pump hours.'],['收班前查看尾水和回流。','Look for drainage and return flow before closing.']]},
 fishery:{title:['淡水养殖场','Freshwater fishery'],color:'#3c7585',wash:'#d9e9e7',subtitle:['进水、养殖池与排水','Inlet, ponds & outlet'],intro:['沿着一条水路看进水、增氧和出水，把设备用电放回养殖的一天。','Follow incoming water, pond aeration and discharge through a working day.'],obj:{
 inlet:[['进水渠','Inlet'],['比较进水温度和供水时间，才有条件解释池中的变化。','Inlet temperature and supply timing provide a reference for changes in the ponds.'],['水源与取水泵','Water source and pump'],['养殖池','Pond']],
 pond:[['养殖池','Pond'],['增氧机用电可以记账。要评估服务是否足够，还需同期的溶氧和养殖负荷。','Aeration electricity can be counted. Oxygen measurements and stocking load help judge the service delivered.'],['进水与增氧机','Inlet and aerators'],['池水与出水口','Pond water and outlet']],
 outlet:[['出水口','Outlet'],['排水温度、流量和水质能帮助比较上下游；实际影响还取决于受纳水体。','Outlet temperature, flow and quality help compare upstream and downstream conditions. The receiving water matters.'],['养殖池排水','Pond discharge'],['受纳水体','Receiving water']]},
 phases:[['凌晨查看增氧运行与最低溶氧。','Check overnight aeration and oxygen lows.'],['晨间巡池，核对进水与投喂。','Inspect inlet flow and feeding in the morning.'],['午后记录池温与设备运行。','Record pond temperature and equipment hours.'],['夜前复查增氧和出水状态。','Recheck aeration and the outlet before night.']]},
 forest:{title:['林场','Working forest'],color:'#39634e',wash:'#dce8d8',subtitle:['高地林分、林道与河岸缓冲带','Upland forest, track & riparian buffer'],intro:['从高地经营林沿林道下坡，到河边的缓冲林带；分别查看机械用油和进入溪流的径流。','Follow the track down from the managed upland forest to the riparian strip. Check machinery fuel on the slope and runoff at the stream.'],obj:{
 stand:[['林分','Forest stand'],['林分记录说明作业位置、时间与强度。估算机具油耗时，先界定本期作业。','Stand records describe the location and timing of work. Bound the job before estimating machinery fuel.'],['场地、天气与人工作业','Site, weather and crews'],['采运作业道','Extraction and haul tracks']],
 track:[['作业道','Haul track'],['运输耗油与里程、载重和路况有关。雨后的径流也是需要记录的另一条线索。','Haul fuel depends on distance, load and road condition. Runoff after rain is a separate observation.'],['机具和车辆','Machinery and vehicles'],['装运点与路边排水','Loading area and roadside drainage']],
 buffer:[['河岸缓冲带','Stream buffer'],['河岸缓冲带是观察泥沙、遮阴与水温的地点。用油记录不能直接给出河流水质。','A buffer is a place to observe sediment, shade and water temperature. Fuel records alone do not measure stream quality.'],['坡面与道路来水','Hillslope and track runoff'],['下游河段','Downstream reach']]},
 phases:[['班前核对天气与道路通行。','Check weather and track access before work.'],['晨间记录出勤机具和开工小时。','Record active machinery and start times.'],['午后核对运输里程与加油。','Compare haul distance and refuelling records.'],['收班记录油量和河岸观察。','Log fuel and streamside observations at shift end.']]}
};
const current=catalog[sector], storeName='climateos.portal.v1.', researchBase='https://climateos-watershed-launch.minshu.chatgpt.site/research';
const NOTESECT=notebook&&ids.includes(given)?sector:'';
const sectorPath=s=>'/places/'+s+'/';
function renderNav(){
 const getSwitch=l=>{const u=new URL(location.href);if(l==='en')u.searchParams.set('lang','en');else u.searchParams.set('lang','zh');return u.pathname+u.search+u.hash};
 $('#mast').innerHTML='<div class="mast"><a class="brand" href="'+link('/')+'">'+branding+'ClimateOS</a><nav aria-label="'+t('主导航','Main navigation')+'"><a '+(!notebook?'aria-current="page"':'')+' href="'+link('/')+'">'+t('流域地图','Atlas')+'</a><a '+(notebook?'aria-current="page"':'')+' href="'+link('/notebook/',routeId?{sector}:{} )+'">'+t('研究手记','Notebook')+'</a><a href="'+link('/commons/')+'">'+t('共建流域','Participate')+'</a></nav><div class="language" aria-label="'+t('语言','Language')+'"><a lang="zh-CN" '+(!en?'aria-current="true"':'')+' href="'+safe(getSwitch('zh'))+'">中</a><a lang="en" '+(en?'aria-current="true"':'')+' href="'+safe(getSwitch('en'))+'">EN</a></div></div>';
 $('#foot').innerHTML='<div class="footer"><a class="brand" href="'+link('/')+'">'+branding+'ClimateOS</a><span>'+t('流域图志 · 场地与环境共建','Watershed Atlas · Places and their environment')+'</span></div>';
}
function title(h,p,tag=''){return '<div class="intro"><div><h1>'+h+'</h1><p>'+p+'</p></div>'+(tag?'<span class="context-label">'+icon('pin')+tag+'</span>':'')+'</div>'}
function crumb(){return '<a class="crumb" href="'+link('/')+'">'+icon('back')+t('返回流域地图','Back to the atlas')+'</a>'}
function mapPanel(detail){
 return '<div class="mapplate"><div class="map-hd"><strong>'+icon('map')+t('空间地图','Spatial map')+'</strong><span class="mapstatus">'+t('概念场景','Illustrative scene')+'</span></div><div class="scene-box"><canvas id="world" tabindex="0" aria-label="'+t('可点击场景，可用旁边的按钮选择','Interactive scene. Use the adjacent buttons to select a place.')+'"></canvas></div>'+(detail?'<div class="timebar"><label for="hour">'+t('场地时间','Site time')+'</label><input id="hour" type="range" min="0" max="23" value="8"><output id="site-hour" class="clock-value">08:00</output></div>':'')+(!detail?'<details class="valley-section" id="valley-section"><summary>'+t('看山脊到河岸的剖面','See the ridge-to-river section')+'</summary><div id="profile-body"></div></details>':'')+'<div class="map-ft"><span>'+icon('layers')+' '+t('等高距 5 米 · 高程为示意值','5 m contours · illustrative elevations')+'</span><button class="quiet" id="motion" type="button"></button></div></div>';
}
function notebookHref(s){return link('/notebook/',s?{sector:s}:{})}
function notebookCta(s){return '<section class="home-note"><div><strong>'+icon('book')+' '+t('这个场地让你想到什么问题？','What would you like to investigate?')+'</strong><p>'+t('把问题和所属行业记在自己的浏览器里。','Keep a question and its sector in your own browser.')+'</p></div><a class="btn" href="'+notebookHref(s)+'">'+t('打开研究手记','Open notebook')+'</a></section>'}
function commonsInvite(){
 return '<section class="home-note commons-invite"><div><strong>'+t('这条河要为枯水季留多少水？','How much water should we carry into a dry season?')+'</strong><p>'+t('带一个场地问题、比较三个月的供水情景，或贡献一份公开资料。','Bring a site question, compare three months of water supply, or contribute a public source.')+'</p></div><a class="btn" href="'+link('/commons/')+'">'+t('参与流域共建','Join the watershed project')+'</a></section>';
}
function renderHome(){
 document.title=t('流域图志','Watershed Atlas')+' · ClimateOS';
 $('#main').innerHTML='<div class="page">'+title(t('走进一个流域','Explore a watershed'),t('从山脊顺坡到河岸，选一个熟悉的场地，看看它怎样用水、用热，又给下游留下什么问题。','Follow the slope from ridge to river. Choose a place to see how it uses water and heat, and what that might mean downstream.'),'')+'<div class="overview">'+mapPanel(false)+'<section class="panel sectors"><h2>'+t('选择一个场地','Choose a place')+'</h2><div class="sector-list">'+ids.map(k=>{const s=catalog[k];return '<a class="sector-row" href="'+link(sectorPath(k))+'" style="--sector:'+s.color+';--wash:'+s.wash+'"><span class="iconbox">'+icon(k)+'</span><span><span class="row-title">'+phrase(s.title)+'</span><span class="row-sub">'+phrase(s.subtitle)+'</span></span><span class="go">'+icon('arrow')+'</span></a>'}).join('')+'</div><div class="panel-bottom">'+t('地图上的场地也可以直接点开。','You can also open a place directly on the map.')+'</div></section></div>'+commonsInvite()+notebookCta('')+'</div>';
 mountScene('overview',key=>{if(ids.includes(key))location.assign(link(sectorPath(key)))});
}
let scene=null,isPaused=!!(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches),active='',hour=8,imported=null,lastWeather=null;
function mountScene(s,onSelect){
 if(window.WatershedScene)scene=window.WatershedScene.mount($('#world'),{sector:s,lang,onSelect});
 else $('#world').insertAdjacentHTML('afterend','<span class="no-scene">'+t('可通过场地按钮浏览。','Explore using the place buttons.')+'</span>');
 const section=$('#valley-section');
 if(section){
   section.ontoggle=()=>{scene?.setSection?.(section.open);if(section.open)drawSection()};
 }
 const motion=$('#motion');function setMotion(){scene?.setPaused?.(isPaused);motion.textContent=isPaused?t('开启动画','Start motion'):t('暂停动画','Pause motion');motion.setAttribute('aria-pressed',String(isPaused))}
 motion.onclick=()=>{isPaused=!isPaused;setMotion()};setMotion();
}
function drawSection(){
 const box=$('#profile-body'), section=window.WatershedScene?.section;
 if(!box||!section?.points?.length)return;
 const pts=section.points, last=pts[pts.length-1];
 const floor=Math.floor(Math.min(...pts.map(p=>p.elevation))/5)*5;
 const ceiling=Math.ceil(Math.max(...pts.map(p=>p.elevation))/5)*5;
 const X=d=>42+408*d/last.distance, Y=h=>108-77*(h-floor)/Math.max(5,ceiling-floor);
 const path=pts.map((p,i)=>(i?'L':'M')+X(p.distance).toFixed(1)+' '+Y(p.elevation).toFixed(1)).join(' ');
 const river=pts.reduce((prev,p)=>Math.abs(p.distance-section.riverDistance)<Math.abs(prev.distance-section.riverDistance)?p:prev);
 const svg='<svg viewBox="0 0 485 140" role="img" aria-label="'+t('A 到 B 的地形剖面，含示意高程与河道。','Terrain section A to B, with illustrative elevations and the river.')+'">'+
 '<path d="'+path+' L450 110 L42 110 Z" fill="#e1ead8"/><path d="'+path+'" fill="none" stroke="#426e4d" stroke-width="2.8"/>'+
 [floor,ceiling].map(h=>'<path d="M42 '+Y(h)+' H450" stroke="#708175" opacity=".3" stroke-dasharray="3 5"/><text x="36" y="'+(Y(h)+4)+'" text-anchor="end">'+format(h)+' m</text>').join('')+
 '<circle cx="'+X(river.distance)+'" cy="'+Y(river.elevation)+'" r="4" fill="#176985"/><text x="'+X(river.distance)+'" y="'+(Y(river.elevation)-10)+'" text-anchor="middle">'+t('河道','River')+'</text>'+
 '<text x="42" y="20">A · '+t('高地','Upland')+'</text><text x="450" y="20" text-anchor="end">B · '+t('对岸','Far bank')+'</text><text x="42" y="130">0 m</text><text x="450" y="130" text-anchor="end">'+format(Math.round(last.distance))+' m</text></svg>';
 const levels='A '+format(pts[0].elevation)+' m · '+t('河道','River')+' '+format(river.elevation)+' m · B '+format(last.elevation)+' m';
 box.innerHTML=svg+'<p><strong>'+levels+'</strong></p><p>'+t('剖面与等高线取自同一个示意地形。横轴读距离，纵轴读高程，两轴比例不同。','The section and contours use the same illustrative surface. Distance and elevation use separate scales.')+'</p>';
}
function objects(){
 const data=current.obj[active];if(!data)return;
 $('#object-name').textContent=phrase(data[0]);$('#object-desc').textContent=phrase(data[1]);$('#upstream').textContent=phrase(data[2]);$('#downstream').textContent=phrase(data[3]);
 $('#daypart').textContent=String(hour).padStart(2,'0')+':00 · '+phrase(current.phases[Math.floor(hour/6)]);$('#site-hour').textContent=String(hour).padStart(2,'0')+':00';
 $$('[data-node]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.node===active)));scene?.setActive?.(active);scene?.setTime?.(hour);
}
function panelObjects(){
 return '<section class="panel object-info"><h2>'+t('场地的一天','A working day')+'</h2><div class="obj-tabs">'+Object.keys(current.obj).map(k=>'<button type="button" data-node="'+k+'">'+phrase(current.obj[k][0])+'</button>').join('')+'</div><div aria-live="polite"><h3 id="object-name"></h3><p id="object-desc"></p><div id="daypart" class="phase"></div><div class="relationship"><div><b>'+t('来自','From')+'</b><span id="upstream"></span></div><div><b>'+t('流向','To')+'</b><span id="downstream"></span></div></div></div>'+(routeId==='factory'?'<a class="button-link" href="'+(en?'/factory-atlas/english.html':'/factory-atlas/')+'">'+icon('map')+t('查看完整 24 小时工厂地图','Open the full 24-hour factory atlas')+'</a>':'')+'</section>';
}
function toolsMarkup(){
 return '<div class="tools"><section class="tool" id="estimate-tool"><span class="section-lead">'+icon('chart')+' '+t('年度粗算','Annual estimate')+'</span><h2>'+t('这项服务一年花多少？','What does a year of this service cost?')+'</h2><div id="calc"></div></section><section class="tool" id="meter-tool"><span class="section-lead">'+icon('layers')+' '+t('本机台账','Local records')+'</span><h2>'+t('读自己的表计记录','Read your meter records')+'</h2><div id="meter"></div></section><section class="tool" id="weather-tool"><span class="section-lead">'+icon('weather')+' '+t('公共资料','Public data')+'</span><h2>'+t('同一天的天气','Weather for the same day')+'</h2><div id="weather"></div></section><section class="tool" id="share-tool"><span class="section-lead">'+icon('book')+' '+t('授权摘要','Approved summary')+'</span><h2>'+t('带走或读入一份摘要','Take or read a summary')+'</h2><div id="share"></div></section></div>';
}
function renderSector(){
 document.title=phrase(current.title)+' · ClimateOS';active=Object.keys(current.obj)[0];
 $('#main').innerHTML='<div class="page">'+crumb()+title(phrase(current.title),phrase(current.intro),phrase(current.subtitle))+'<div class="tool-jumps"><a href="#estimate-tool">'+icon('chart')+t('算一年的账','Estimate a year')+'</a><a href="#meter-tool">'+icon('layers')+t('读表计记录','Read meter records')+'</a></div><div class="field-top">'+mapPanel(true)+panelObjects()+'</div><section class="lower"><h2 class="section-title">'+t('场地工具','Field tools')+'</h2>'+toolsMarkup()+'</section>'+notebookCta(sector)+'</div>';
 mountScene(sector,key=>{if(Object.hasOwn(current.obj,key)){active=key;objects()}});objects();$$('[data-node]').forEach(b=>b.onclick=()=>{active=b.dataset.node;objects()});$('#hour').oninput=e=>{hour=Number(e.target.value);objects()};initCalc();initMeter();initWeather();initShare();
}
function labelled(zh,enText,id){return '<label for="'+id+'">'+t(zh,enText)+'</label>'}
function browserStore(op,key,value){try{const k=storeName+key;if(op==='read')return localStorage.getItem(k);if(op==='remove')localStorage.removeItem(k);else localStorage.setItem(k,value);return true}catch{return null}}
function download(filename,content,type){
 const u=URL.createObjectURL(new Blob([content],{type})),a=document.createElement('a');a.href=u;a.download=filename;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),1200);
}
function flash(id,txt,error=false){const el=$(id);if(el){el.textContent=txt;el.classList.toggle('error',error)}}
const unitView=u=>u==='m3'?'m³':u;
let config=null,estimate=null,calcOrigin='example';
function readCalc(){return Object.fromEntries($$('[data-value]').map(i=>[i.dataset.value,i.value]))}
function updateCalc(){
 try{estimate=window.WatershedLedger.estimate(sector,readCalc());$('#calc-total').innerHTML='<strong>'+format(estimate.quantity)+' '+safe(unitView(estimate.unit))+'</strong> / '+t('年','year')+(Number.isFinite(estimate.costAUD)?' · <strong>A$'+format(estimate.costAUD)+'</strong> / '+t('年','year'):'');}
 catch(err){estimate=null;$('#calc-total').textContent=err.message}
 $('#origin').textContent=calcOrigin==='example'?t('示例输入 · 估算','Example inputs · estimate'):t('自填输入 · 估算','Custom inputs · estimate');
}
function initCalc(){
 const mod=window.WatershedLedger;if(!mod){$('#calc').textContent=t('计算工具未能加载。','Calculator could not load.');return}
 config=mod.sectors[sector];if(!config)return;
 let saved={};try{const record=JSON.parse(browserStore('read','calc.'+sector)||'null');if(record&&record.values&&config.fields.every(f=>Object.hasOwn(record.values,f.key))){mod.estimate(sector,record.values);saved=record.values;calcOrigin=record.origin==='example'?'example':'custom'}}catch{}
 if(sector==='fishery')$('#estimate-tool h2').textContent=t('这一年的增氧用电量？','How much power will aeration use this year?');
 const unit=u=>en?({'次/yr':'events/yr','班/yr':'shifts/yr'}[u]||u):u;
 $('#calc').innerHTML='<span class="minor" id="origin"></span><div class="fields">'+config.fields.map(f=>'<label>'+safe(en?f.labelEn:f.label)+' · '+safe(unit(f.unit))+'<input type="number" data-value="'+f.key+'" min="'+f.min+'" '+(f.max!==null?'max="'+f.max+'"':'')+' step="'+(f.integer?'1':'any')+'" value="'+safe(saved[f.key]??f.example)+'"></label>').join('')+'</div><div id="calc-total" class="result" aria-live="polite"></div><p class="minor">'+safe(en?config.boundaryEn:config.boundary)+'</p><div class="actions"><button id="save-params">'+t('保存到本机','Save on this device')+'</button><button id="clear-params">'+t('清空并还原示例','Clear and reset example')+'</button></div><p id="calc-msg" class="feedback" role="status"></p><details><summary>'+t('计算依据','Calculation basis')+'</summary><p class="minor">'+safe(en?'Multiply the first two inputs for annual quantity, then multiply by tariff for usage cost. Aeration uses power × hours × days.':'前两项相乘得年用量，再乘单位价格得用量费用。增氧用电按功率 × 时数 × 天数估算。')+' <a href="'+safe(config.source.url)+'" rel="noopener noreferrer" target="_blank">'+safe(config.source.title)+'</a></p></details>';
 $$('[data-value]').forEach(i=>i.oninput=()=>{calcOrigin='custom';updateCalc();flash('#calc-msg','')});
 $('#save-params').onclick=()=>{if(!estimate){flash('#calc-msg',t('请先填写有效数字。','Enter valid inputs first.'),true);return}const worked=browserStore('write','calc.'+sector,JSON.stringify({values:readCalc(),origin:calcOrigin}));flash('#calc-msg',worked?t('已保存本行业的输入。','Sector inputs saved locally.'):t('浏览器存储不可用。','Local storage is unavailable.'),!worked)};
 $('#clear-params').onclick=()=>{const worked=browserStore('remove','calc.'+sector);config.fields.forEach(f=>{$('[data-value="'+f.key+'"]').value=f.example});calcOrigin='example';updateCalc();flash('#calc-msg',worked?t('本机输入已清空，当前为示例。','Saved inputs cleared. Showing the example.'):t('无法更改本机存储。','Local storage is unavailable.'),!worked)};
 updateCalc();
}
let csvText='',meterSeq=0,weatherSeq=0;
function initMeter(){
 const lib=window.WatershedLedger;if(!lib||!config)return;
 $('#meter').innerHTML='<p>'+t('选择 UTF-8 CSV，在浏览器内核对读数、重复项和有效覆盖。','Check readings, duplicates and coverage in a local UTF-8 CSV.')+'</p><div class="fields"><label>'+t('表计类型','Reading type')+'<select id="meter-mode"><option value="increment">'+t('区间用量','Interval usage')+'</option><option value="cumulative">'+t('累计表盘','Cumulative register')+'</option></select></label><label>'+t('预期间隔（分钟，可选）','Expected interval (min, optional)')+'<input type="number" min="1" step="1" id="meter-gap" placeholder="1440"></label></div><div class="actions"><label class="filelabel">'+t('选择 CSV','Choose CSV')+'<input id="csv-file" type="file" accept=".csv,text/csv"></label><button id="csv-demo">'+t('试用示例','Try a sample')+'</button><button id="csv-template">'+t('下载示例','Download sample')+'</button></div><div id="csv-out" aria-live="polite"></div><button id="csv-clear" class="quiet" type="button" hidden>'+t('清空本次读数','Clear readings')+'</button><details><summary>'+t('CSV 格式','CSV format')+'</summary><p class="minor">'+safe(en?lib.instructionsEn:lib.instructions)+'</p></details>';
 let sample=false;
 const localActions=document.createElement('div');localActions.className='actions';
 localActions.innerHTML='<button id="csv-save">'+t('保存本次 CSV 到本机','Save this CSV locally')+'</button><button id="csv-forget">'+t('删除本机 CSV','Delete saved CSV')+'</button>';
 $('#meter').append(localActions);const memo=document.createElement('p');memo.id='csv-memo';memo.className='feedback';memo.setAttribute('role','status');$('#meter').append(memo);
 function parse(){
  imported=null;$('#csv-clear').hidden=!csvText;if(!csvText){$('#csv-out').innerHTML='';updateWeather();return}
  try{const minutes=$('#meter-gap').value;const options={mode:$('#meter-mode').value,expectedUnit:config.unit};if(minutes)options.expectedIntervalMinutes=Number(minutes);const data=lib.parseCSV(csvText,options);imported={...data,sample};
   const summary=(data.quantity!==null?format(data.quantity)+' '+safe(unitView(data.unit)):t('逐表列示','Per meter'))+' · '+format(data.records)+' '+t('条有效读数','valid readings');
   const meterRows=data.totalsByMeter.length>1?'<ul>'+data.totalsByMeter.slice(0,8).map(m=>'<li>'+safe(m.meter)+' · '+format(m.quantity)+' '+safe(unitView(data.unit))+'</li>').join('')+'</ul>':'';
   $('#csv-out').innerHTML='<div class="result"><strong>'+summary+'</strong><br>'+safe(String(data.start??'—'))+' — '+safe(String(data.end??'—'))+'</div><p class="minor">'+(sample?t('示例台账','Sample records'):t('导入台账','Imported records'))+' · '+t('重复','Duplicates')+' '+format(data.duplicates)+' · '+t('重置','Resets')+' '+format(data.resets)+' · '+t('长间隔','Gaps')+' '+format(data.gaps)+'</p>'+meterRows+(data.issues.length?'<details><summary>'+t('查看记录提示','Review issues')+' ('+format(data.issues.length)+')</summary><ul>'+data.issues.slice(0,20).map(x=>'<li>'+safe(en?x.messageEn:x.message)+'</li>').join('')+'</ul></details>':'');
  }catch(err){$('#csv-out').innerHTML='<p class="feedback error">'+safe(err.message)+'</p>'}
  updateWeather();
 }
 $('#csv-file').onchange=async e=>{const seq=++meterSeq;const f=e.target.files[0];if(!f)return;try{if(f.size>2000000)throw Error(t('请选择不超过 2 MB 的 CSV。','Choose a CSV up to 2 MB.'));const raw=await f.text();if(seq!==meterSeq)return;sample=false;csvText=raw;parse()}catch(err){if(seq!==meterSeq)return;csvText='';parse();flash('#csv-out',err.message,true)}};
 $('#csv-demo').onclick=()=>{meterSeq++;sample=true;$('#csv-file').value='';csvText=lib.sampleCSV(sector,$('#meter-mode').value);parse()};
 $('#csv-template').onclick=()=>download('ClimateOS-'+sector+'-'+$('#meter-mode').value+'.csv',lib.sampleCSV(sector,$('#meter-mode').value),'text/csv;charset=utf-8');
 $('#csv-clear').onclick=()=>{meterSeq++;$('#csv-file').value='';csvText='';sample=false;parse()};
 $('#meter-mode').onchange=()=>{if(sample)csvText=lib.sampleCSV(sector,$('#meter-mode').value);parse()};$('#meter-gap').onchange=parse;
 $('#csv-save').onclick=()=>{if(!csvText||!imported){flash('#csv-memo',t('请先导入有效记录。','Import valid records first.'),true);return}const ok=browserStore('save','csv.'+sector,JSON.stringify({text:csvText,sample,mode:$('#meter-mode').value,gap:$('#meter-gap').value}));flash('#csv-memo',ok?t('已仅保存到这个浏览器。','Saved in this browser only.'):t('本机空间不足或存储不可用。','Storage is full or unavailable.'),!ok)};
 $('#csv-forget').onclick=()=>{const ok=browserStore('remove','csv.'+sector);meterSeq++;csvText='';sample=false;$('#csv-file').value='';parse();flash('#csv-memo',ok?t('本机与当前读数已清空。','Saved and current readings cleared.'):t('本机存储不可用。','Local storage is unavailable.'),!ok)};
 try{const v=JSON.parse(browserStore('read','csv.'+sector)||'null');if(v&&typeof v.text==='string'&&v.text.length<=2000000&&['increment','cumulative'].includes(v.mode)){csvText=v.text;sample=v.sample===true;$('#meter-mode').value=v.mode;$('#meter-gap').value=v.gap||'';parse();flash('#csv-memo',t('已载入上次明确保存的本机记录。','Loaded the readings you saved on this device.'))}}catch{}
}
function dateRange(){return imported?.dates?.length?imported.dates:[$('#wx-date').value].filter(Boolean)}
function updateWeather(result=null){
 if(!$('#wx-result')||!window.WatershedContext)return;
 if(result===null){weatherSeq++;$('#wx-net').disabled=false}
 const townId=$('#wx-town').value;const rowset=result||window.WatershedContext.matchWeather(townId,dateRange());lastWeather=rowset;const src=rowset.source;$('#wx-date').disabled=!!imported?.dates?.length;
 const rows=rowset.rows.slice(0,4),path=rowset.town?.mapUrl;
 $('#wx-result').innerHTML='<div class="result"><strong>'+safe(rowset.town?.label||'')+'</strong> · '+format(rowset.matchedCount)+' / '+format(rowset.rows.length)+' '+t('日匹配','days matched')+(rowset.rows.length?'<br>'+rows.map(w=>safe(w.date)+' · '+(w.matched?format(w.tempC)+' °C · '+format(w.rainMm)+' mm':t('无覆盖','no coverage'))).join('<br>'):'')+(rowset.rows.length>4?'<br>'+t('仅显示前四日','First four days shown'):'')+'</div><p class="minor">'+(result&&rowset.status==='online'?t('在线公开再分析','Online public reanalysis'):result&&rowset.status!=='snapshot'?t('返回状态','Lookup status')+' '+safe(rowset.status):t('离线公开再分析样本 · 2025 年 1 月','Saved public reanalysis · January 2025'))+' · '+t('日均气温 / 日降水，约 0.25° 网格。','Daily mean air temperature and rainfall, about 0.25° grid.')+'</p><div class="params-links"><a href="'+safe(src.url)+'" rel="noopener noreferrer" target="_blank">'+safe(src.label)+'</a><a href="'+safe(src.licenseUrl)+'" rel="noopener noreferrer" target="_blank">'+safe(src.license)+'</a><a href="'+safe(src.termsUrl)+'" rel="noopener noreferrer" target="_blank">'+t('联网服务使用条件','Online service terms')+'</a>'+(path?'<a href="'+safe(path)+'" rel="noopener noreferrer" target="_blank">'+t('用 Google 地图查看城镇','View town in Google Maps')+'</a>':'')+'</div>';
}
function initWeather(){
 const ctx=window.WatershedContext;if(!ctx){$('#weather').textContent=t('天气资料未加载。','Weather data unavailable.');return}
 $('#weather').innerHTML='<p>'+t('导入 CSV 后，用量与城镇天气按日期对照。即使出现在同一天，判断场地是否影响气温还需要现场和对照数据。','Imported CSV readings are matched to town weather by date. To judge whether the site affects air temperature, we also need local observations and a comparison.')+'</p><div class="fields"><label>'+t('城镇','Town')+'<select id="wx-town">'+Object.values(ctx.TOWNS).map(x=>'<option value="'+safe(x.id)+'">'+safe(x.label)+'</option>').join('')+'</select></label><label>'+t('日期','Date')+'<input id="wx-date" type="date" value="2025-01-01"></label></div><div id="wx-result" aria-live="polite"></div><div class="actions"><button id="wx-net" type="button">'+t('联网查此时段（非商业研究）','Look up online (non-commercial research)')+'</button></div><p class="minor">'+t('联网时仅发送城镇中心与起止日期。','The online request shares only the town centre and date range.')+'</p>';
 $('#wx-town').onchange=()=>updateWeather();$('#wx-date').onchange=()=>updateWeather();
 $('#wx-net').onclick=async()=>{const seq=++weatherSeq,btn=$('#wx-net');btn.disabled=true;try{const result=await ctx.lookupWeather($('#wx-town').value,dateRange(),{nonCommercial:true});if(seq===weatherSeq)updateWeather(result)}catch{if(seq===weatherSeq)flash('#wx-result',t('本次联网查询失败。','Online lookup failed.'),true)}finally{if(seq===weatherSeq)btn.disabled=false}};updateWeather();
}
const TYPES=new Set(['annual_estimate','observed_records','example_records']),FORMAT='climateos.watershed-summary.v1';
function buildSummary(){
 const k=$('#summary-kind').value;let form;
 if(k==='annual_estimate'){if(!estimate)throw Error(t('请先补全年度测算。','Complete the annual estimate first.'));form={quantity:estimate.quantity,unit:estimate.unit,costAUD:estimate.costAUD,example:calcOrigin==='example'}}
 else{if(!imported)throw Error(t('请先读入 CSV 或试用示例。','Import a CSV or try a sample first.'));if(imported.quantity===null)throw Error(t('多表或区间不足时无法导出单一用量。','A single quantity is unavailable for these meters or intervals.'));form={quantity:imported.quantity,unit:imported.unit,records:imported.records,example:imported.sample}}
 return {schema:FORMAT,sector,scope:'recipient-review-only',basis:k==='annual_estimate'?k:(imported.sample?'example_records':'observed_records'),...form};
}
function validSummary(v){
 const isNumber=n=>typeof n==='number'&&Number.isFinite(n)&&n>=0;
 return v&&v.schema===FORMAT&&ids.includes(v.sector)&&v.scope==='recipient-review-only'&&TYPES.has(v.basis)&&typeof v.example==='boolean'&&isNumber(v.quantity)&&['kWh','m3','L'].includes(v.unit)&&v.unit===window.WatershedLedger?.sectors[v.sector]?.unit&&(v.basis==='annual_estimate'?(v.costAUD===null||isNumber(v.costAUD)):Number.isSafeInteger(v.records)&&v.records>=0&&v.example===(v.basis==='example_records'));
}
function preview(v){if(!validSummary(v))throw Error(t('摘要版本或字段无效。','Invalid summary version or fields.'));return phrase(catalog[v.sector].title)+' · '+(v.basis==='annual_estimate'?t('年估算','Annual estimate'):t('期间记录','Period readings'))+' · '+format(v.quantity)+' '+unitView(v.unit)+(Number.isFinite(v.costAUD)?' · A$'+format(v.costAUD):'')+(v.example?' · '+t('示例','Example'):'')}
function initShare(){
 $('#share').innerHTML='<p>'+t('只导出所选汇总值及其计算类型。原始读数、位置和手记留在浏览器。','Export a selected total and its basis. Raw readings, locations and notes stay in this browser.')+'</p><div class="fields"><label>'+t('内容','Contents')+'<select id="summary-kind"><option value="annual_estimate">'+t('本页年度估算','Annual estimate')+'</option><option value="records">'+t('本次 CSV 统计','Imported CSV total')+'</option></select></label></div><label class="check"><input type="checkbox" id="approve"><span>'+t('我有权分享这项汇总，并同意接收方仅用于审阅。','I am authorised to share this total for recipient review only.')+'</span></label><div class="actions"><button id="export-summary" class="primary">'+t('导出摘要 JSON','Export summary JSON')+'</button><label class="filelabel">'+t('读入摘要','Read summary')+'<input id="read-summary" type="file" accept=".json,application/json"></label></div><p class="feedback import-summary" id="summary-result" role="status"></p>';
 $('#export-summary').onclick=()=>{try{if(!$('#approve').checked)throw Error(t('请确认分享权限与用途。','Confirm the permission and purpose first.'));const data=buildSummary();const line=preview(data);download('ClimateOS-'+sector+'-summary.json',JSON.stringify(data,null,2)+'\n','application/json');flash('#summary-result',t('已导出','Exported')+' · '+line)}catch(err){flash('#summary-result',err.message,true)}};
 $('#read-summary').onchange=async e=>{const f=e.target.files[0];if(!f)return;try{if(f.size>64000)throw Error(t('文件超过 64 KB。','File exceeds 64 KB.'));const line=preview(JSON.parse(await f.text()));flash('#summary-result',t('读取成功 · 限接收方审阅','Read locally · recipient review only')+' · '+line)}catch(err){flash('#summary-result',t('无法读入摘要。','Cannot read summary.')+' '+err.message,true)}};
}
function parseNotes(){try{const raw=JSON.parse(browserStore('read','notes')||'[]');return Array.isArray(raw)?raw.filter(n=>n&&typeof n.text==='string'&&typeof n.date==='string'&&(!n.sector||ids.includes(n.sector))).slice(0,200):[]}catch{return []}}
function notebookFilter(){const s=$('#note-sector').value;return ids.includes(s)?s:''}
function renderNotes(){
 const s=notebookFilter();
 const prompts={
  factory:['晚班开始时，哪些设备还有可用的余热？','Which equipment still has useful heat at the start of the late shift?'],
  farm:['上次灌溉取了多少水，排水沟什么时候开始有水？','How much water did the last irrigation draw, and when did water reach the drain?'],
  fishery:['昨晚增氧机开了多久，清晨的溶氧读数是多少？','How long did the aerator run last night, and what was the oxygen reading at dawn?'],
  forest:['同样一车木材，雨后的作业道上用了多少柴油？','For the same load of timber, how much diesel was used on the wet track?']
 };
 $('#note-text').placeholder=s?phrase(prompts[s]):t('今天你在场地或河边看到了什么？','What did you notice at your site or by the river today?');
 const all=parseNotes(),notes=all.filter(n=>!s||n.sector===s);
 $('#saved-notes').innerHTML=notes.length?'<ul class="notes">'+notes.map(n=>'<li><small>'+safe(n.date)+' · '+(n.sector?phrase(catalog[n.sector].title):t('全流域','Watershed'))+'</small>'+safe(n.text)+'</li>').join('')+'</ul>':'<p class="minor">'+t('本机还没有这个范围的手记。','No local notes for this view yet.')+'</p>';
 $('#clear-notes').disabled=!notes.length;$('#research-link').href=researchBase+'?sector='+(s||'overview')+'&lang='+lang;
}
function renderNotebook(){
 document.title=t('研究手记','Field notebook')+' · ClimateOS';
 $('#main').innerHTML='<div class="page">'+crumb()+title(t('研究手记','Field notebook'),t('从一个问题开始。把自己的观察写在本机，也可以查看公开资料或进入两轮研究。','Start with a question. Keep observations on this device, check public sources or open the two-round study.'))+'<div class="notebooks"><section class="notecard"><h2>'+t('写下一条观察','Write an observation')+'</h2><div class="fields"><label>'+t('场地范围','Place')+'<select id="note-sector"><option value="">'+t('全流域','Whole watershed')+'</option>'+ids.map(id=>'<option value="'+id+'" '+(id===NOTESECT?'selected':'')+'>'+phrase(catalog[id].title)+'</option>').join('')+'</select></label></div><label class="form-field">'+t('我的问题或观察','My question or observation')+'<textarea id="note-text" rows="3" maxlength="1200" ></textarea></label><div class="actions"><button class="primary" id="add-note">'+t('保存到本机','Save on this device')+'</button></div><p id="note-status" class="feedback" role="status"></p></section><section class="notelist"><h2>'+t('已存手记','Saved notes')+'</h2><div id="saved-notes"></div><div class="actions"><button id="clear-notes">'+t('清除此范围的手记','Clear notes in this view')+'</button></div><a id="research-link" class="button-link" rel="noopener noreferrer" target="_blank">'+t('进入私有两轮研究页','Open private two-round research')+' '+icon('arrow')+'</a><p class="minor">'+t('仅带入行业和语言。访问权限由研究站管理。','Only the sector and language travel with this link. Access is managed by the research site.')+'</p></section></div><section class="lower" data-watershed-public-research data-language="'+lang+'" data-sector="'+(NOTESECT||'factory')+'"></section></div>';
 $('#note-sector').onchange=()=>{const s=notebookFilter();const next=new URL(location.href);if(s)next.searchParams.set('sector',s);else next.searchParams.delete('sector');window.history.replaceState(null,'',next.pathname+next.search+next.hash);renderNav();renderNotes();const pub=$('[data-watershed-public-research]');pub.dataset.sector=s||'factory';window.WatershedPublicResearch?.mount?.(pub,{lang,sector:s||'factory'})};
 $('#add-note').onclick=()=>{const msg=$('#note-text'),clean=msg.value.trim();if(!clean){flash('#note-status',t('请先写下一句话。','Write a question first.'),true);return}const notes=parseNotes();if(notes.length>=200){flash('#note-status',t('本机已存 200 条，请先整理。','200 local notes are stored. Clear a view first.'),true);return}notes.unshift({text:clean,sector:notebookFilter(),date:new Intl.DateTimeFormat('en-CA',{timeZone:'Australia/Sydney',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date())});const ok=browserStore('save','notes',JSON.stringify(notes));if(ok)msg.value='';renderNotes();flash('#note-status',ok?t('已保存在这个浏览器。','Saved in this browser.'):t('浏览器存储不可用。','Local storage is unavailable.'),!ok)};
 $('#clear-notes').onclick=()=>{const s=notebookFilter();if(!window.confirm(t('清除当前显示的本机手记？','Clear the local notes shown in this view?')))return;const keep=s?parseNotes().filter(n=>n.sector!==s):[];const ok=keep.length?browserStore('save','notes',JSON.stringify(keep)):browserStore('remove','notes');renderNotes();flash('#note-status',ok?t('已清除所选手记。','Selected notes cleared.'):t('本机存储不可用。','Local storage unavailable.'),!ok)};
 renderNotes();const js=document.createElement('script');js.src='/public-research.js';document.head.append(js);
}
renderNav();if(notebook)renderNotebook();else if(routeId)renderSector();else renderHome();
window.addEventListener('pagehide',event=>{if(!event.persisted)scene?.destroy?.()},{once:true});
})();
