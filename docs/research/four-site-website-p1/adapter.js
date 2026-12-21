/* Additive frame adapter. Existing map/panel code renders in isolated candidate views. */
(function(){
 'use strict';const bundle=JSON.parse(document.getElementById('safe-bundle').textContent),surface=document.getElementById('surface');
 const el=id=>document.getElementById(id);let serial=0,active=null,checkpoint=null,controller,lastViewJSON='';const views=new Map();
 const json=x=>JSON.stringify(x).replace(/</g,'\\u003c');
 function engine(){if(!window.RelationshipExplorer){const s=document.createElement('script');s.textContent=bundle.engineJs;document.head.append(s);}return window.RelationshipExplorer;}
 function layerBundle(candidate){const registry=structuredClone(bundle.registry),catalog=structuredClone(bundle.catalog);registry.layers=[candidate.layer];registry.canonical_sites=registry.canonical_sites.map(s=>({...s,returned_coordinates:[candidate.batch.history.sites[s.id].grid.latitude,candidate.batch.history.sites[s.id].grid.longitude],api_returned_elevation_m:candidate.batch.history.sites[s.id].grid.elevation}));catalog.assets=catalog.assets.map(a=>a.id===candidate.layer.id?candidate.layer:a);return {registry,catalog};}
 function documentFor(candidate,id,fault){
  let page=bundle.baseTemplate.replace('__SAFE_FROZEN__',json(candidate.batch.history));
  const initial={cursor:candidate.cursor,mapLayer:candidate.mapLayer,picked:candidate.picked,query:candidate.query,attempts:candidate.attempts};
  const before=`<script>window.initialView=${json(initial)};window.addEventListener('error',()=>parent.postMessage({kind:'safe-error',id:${json(id)}},'*'));<\/script>`;
  page=page.replace('</head>',before+'</head>');
  if(candidate.flag){const {registry,catalog}=layerBundle(candidate);page=page.replace('<section id="enso"',bundle.panelHtml+'\n<section id="enso"');page=page.replace('</head>','<style>'+bundle.panelCss+'</style></head>');page=page.replace('<a href="#enso">历史背景</a>','<a href="#explorer">关系探索</a>');page=page.replace('</body>',`<script type="application/json" id="rx-registry">${json(registry)}<\/script><script type="application/json" id="rx-evidence">${json(catalog)}<\/script><script>${bundle.engineJs}<\/script><script>${bundle.panelJs}<\/script></body>`);}
  const bridge=`<script>
   state.day=initialView.cursor;state.layer=initialView.mapLayer;state.picked=initialView.picked;refresh();
   for(const b of $('#layers').children)b.setAttribute('aria-pressed',String(b.dataset.layer===state.layer));
   $('#freshness').textContent=${json('离线已验证 · ERA5 截至 '+candidate.labels.cutoff+' UTC · 模型再分析 · 无网络请求')};
   $('#data-link').href=${json(candidate.layer.url)};$('#data-link').textContent='固定 Git 数据版本';
   const report=()=>({cursor:state.day,mapLayer:state.layer,picked:state.picked,query:window.relationshipPrototype?{...RelationshipExplorer.DEFAULTS,...window.relationshipPrototype.getQuery()}:null,attempts:window.relationshipPrototype?.getAttempts()??0,panelResult:window.relationshipPrototype?.getResult()??null,fingerprint:$('#fingerprint').textContent,date:$('#date').textContent});
   const send=()=>parent.postMessage({kind:'safe-view',id:${json(id)},view:report(),height:document.documentElement.scrollHeight},'*');
   for(const event of ['click','input','change'])document.addEventListener(event,()=>queueMicrotask(send));
   new MutationObserver(send).observe(document.getElementById('date'),{childList:true,subtree:true,characterData:true});
   window.addEventListener('message',e=>{if(e.source===parent&&e.data?.kind==='safe-pause')stop();});
   requestAnimationFrame(()=>requestAnimationFrame(()=>{parent.postMessage({kind:${json(fault==='render'?'safe-error':'safe-ready')},id:${json(id)},view:report(),height:document.documentElement.scrollHeight},'*');}));
  <\/script>`;
  return page.replace('</body>',bridge+'</body>');
 }
 function summary(){const s=controller.state();el('state-summary').textContent=JSON.stringify(s?{flag:s.flag,cursor:s.cursor,mapLayer:s.mapLayer,picked:s.picked,cutoff:s.labels.cutoff,source:s.labels.source,receiptSha:s.labels.receiptSha,identity:s.identity,cacheIdentity:s.cacheIdentity,query:s.query,attempts:s.attempts,panelStatus:s.panelResult?.status??null}:null,null,2);el('identity').textContent=s?`本页已验证 commit ${s.identity.commit} · blob ${s.identity.blob} · schema1 · 科学验证 PENDING`:'尚无已验证快照';}
 function notify(n){const label={empty:'尚无已验证状态',ready:'离线批次已验证并切换',failure:'更新失败，保留最后已验证状态',stale:'候选批次过旧或时间异常，保留最后已验证状态',restored:'已精确恢复保留的离线状态'}[n.kind];el('notice').textContent=`${label} · 当前显示截止 ${n.cutoff||'无'} UTC · ${n.code||''}`;el('notice').dataset.kind=n.kind;summary();}
 function discard(view){clearTimeout(view.timer);view.rejectReady(Error('CANDIDATE_DISCARDED'));view.wrapper.remove();views.delete(view.id);}
 const renderer={prepare:async candidate=>{
  // Bound resource use and settle superseded render promises, never leave a hung candidate.
  for(const pending of [...views.values()])if(pending!==active)discard(pending);
  const id='view-'+(++serial),fault=el('fault').value,wrapper=document.createElement('section'),frame=document.createElement('iframe');wrapper.className='view preparing';wrapper.dataset.view=id;frame.title='ClimateOS 四地地图'+(candidate.flag?'与关系探索':'');frame.setAttribute('sandbox','allow-scripts allow-downloads');wrapper.append(frame);
  const style=document.createElement('style');style.textContent=`#surface[data-active="${id}"]>.view[data-view="${id}"]{display:block;position:relative;visibility:visible;pointer-events:auto}`;wrapper.append(style);
  let resolveReady,rejectReady;const ready=new Promise((res,rej)=>{resolveReady=res;rejectReady=rej;});const view={id,wrapper,frame,resolveReady,rejectReady,candidate};views.set(id,view);surface.append(wrapper);view.timer=setTimeout(()=>rejectReady(Error('RENDER_TIMEOUT')),12000);frame.srcdoc=documentFor(candidate,id,fault);
  try{await ready;clearTimeout(view.timer);wrapper.classList.remove('preparing');}catch(e){discard(view);throw e;}
  const previous=active;return {commit(){surface.dataset.active=id;active=view;if(fault==='commit')throw Error('INJECTED_AFTER_SWITCH');},rollback(){if(previous){surface.dataset.active=previous.id;active=previous;}else{delete surface.dataset.active;active=null;}},discard(){discard(view);},cleanup(){for(const v of [...views.values()])if(v!==active)discard(v);lastViewJSON='';}};
 }};
 window.addEventListener('message',event=>{const msg=event.data,view=views.get(msg?.id);if(!view||event.source!==view.frame.contentWindow)return;
  if(msg.kind==='safe-error'){view.rejectReady(Error('CANDIDATE_RENDER_FAILURE'));return;}
  if(msg.height&&Number.isFinite(msg.height))view.frame.style.height=Math.min(30000,Math.max(700,msg.height))+'px';
  if(msg.kind==='safe-ready'){
   const s=view.candidate,v=msg.view;
   if(!v||v.cursor!==s.cursor||v.mapLayer!==s.mapLayer||v.picked!==s.picked||v.attempts!==s.attempts||v.fingerprint!==s.labels.receiptSha||v.date!==s.batch.history.dates[s.cursor]||JSON.stringify(v.query)!==JSON.stringify(s.query)||JSON.stringify(v.panelResult)!==JSON.stringify(s.panelResult)){view.rejectReady(Error('CANDIDATE_VIEW_MISMATCH'));return;}
   view.resolveReady();return;
  }
  if(msg.kind==='safe-view'&&active===view){const sig=JSON.stringify(msg.view);if(sig!==lastViewJSON){try{const s=controller.state();if(msg.view.fingerprint!==s.labels.receiptSha||msg.view.date!==s.batch.history.dates[msg.view.cursor])throw Error('VIEW_IDENTITY');controller.observeView(msg.view);lastViewJSON=sig;summary();}catch{el('notice').textContent='界面状态回执被拒绝；当前数据身份未变化。';}}}
 });
 el('replay-time').textContent=bundle.manifest.replayTimeUTC;
 controller=SafeController.create({contract:SafeContract,manifest:bundle.manifest,now:()=>Date.parse(bundle.manifest.replayTimeUTC)+(el('fault').value==='stale'?40*3600000:0),fetchSnapshot:async id=>{if(el('fault').value==='fetch')throw Error('INJECTED_FETCH_FAILURE');const p=bundle.packets.find(x=>x.id===id);if(!p)throw Error('UNKNOWN_OFFLINE_FIXTURE');const packet=structuredClone(p);if(el('fault').value==='hash')packet.text=packet.text.replace('reanalysis','observation');return packet;},renderer,explore:(...args)=>engine().explore(...args),notify});
 async function apply(){const s=controller.state();await controller.update(el('snapshot').value,{relationshipExplorerEnabled:el('flag').checked,mapLayer:s?.mapLayer,picked:s?.picked,query:s?.query,attempts:s?.flag?s.attempts:1});summary();}
 el('apply').addEventListener('click',apply);el('checkpoint').addEventListener('click',()=>{if(!controller.state())return;checkpoint=controller.checkpoint();el('restore').disabled=false;el('notice').textContent='已保留当前离线已验证状态；未修改生产网站。';});el('restore').addEventListener('click',async()=>{if(checkpoint)await controller.restore(checkpoint);const s=controller.state();el('flag').checked=s?.flag===true;summary();});
 const relationshipExplorerEnabled=false;el('flag').checked=relationshipExplorerEnabled;
 apply();
})();
