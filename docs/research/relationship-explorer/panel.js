(function(){
 'use strict';
 const E=RelationshipExplorer, registry=JSON.parse(document.getElementById('rx-registry').textContent),
   catalog=JSON.parse(document.getElementById('rx-evidence').textContent),layer=registry.layers[0];
 const el=id=>document.getElementById('rx-'+id), numberKeys=['lag','temperature','tolerance','elevationMin','elevationMax','rainfallMin','rainfallMax'];
 let attempts=0, current=null;
 function read(){const q={};for(const key of Object.keys(E.DEFAULTS)){if(key==='track')continue;const value=el(key).value;q[key]=numberKeys.includes(key)?(value.trim()===''?NaN:Number(value)):value;}return q;}
 function set(q){for(const [key,v] of Object.entries(q))if(el(key))el(key).value=v;}
 function value(v){return Number.isFinite(v)?v.toFixed(3):'—';}
 function run(){
  if(attempts>=20){el('budget').textContent='已达本次会话 20 次查询上限；结果保留。';return;}
  attempts++;
  current=E.explore(data,layer,read());
  current.session_attempt=attempts;
  el('budget').textContent=`已查询 ${attempts}/20 · 非独立多重比较，无显著性推断`;
  el('result').dataset.status=current.status;
  const reason={LAG_BEYOND_COVERAGE:'90 日时滞超出 84 日窗；原始文件较长不等于本展示窗有足够配对。',REQUESTED_ELEVATION_SUPPORT_UNKNOWN:'该高程支持未知；不能用 API 返回值替代。',INVALID_BOUNDS:'请输入有限且有序的范围。'}[current.reason]||current.reason||'';
  el('result').textContent=`${current.status} · ${reason} ${current.matched?`匹配 ${current.matched.n} 对；全部合格 ${current.baseline.n} 对。响应单位 ${current.unit}。`:''}`;
  const tbody=el('table').querySelector('tbody');tbody.replaceChildren();
  for(const g of current.groups||[]){const tr=document.createElement('tr');for(const text of [g.group,`${g.matched.n} / ${value(g.matched.mean)}`,`${g.unmatched.n} / ${value(g.unmatched.mean)}`,`${g.baseline.n} / ${value(g.baseline.mean)}`,value(g.difference)]){const td=document.createElement('td');td.textContent=text;tr.append(td);}tbody.append(tr);}
  const {rows,...details}=current;el('details').textContent=JSON.stringify({...details,rows_note:'完整逐对记录随 JSON 导出；日期数组是实际交集，不是连续范围推定。'},null,2);
  syncMap();
 }
 function syncMap(){
  const date=data.dates[state.day],rows=current?.rows?.filter(r=>r.date===date&&r.matched)||[];
  el('map-link').textContent=`原地图游标 ${date} UTC：本条件在该日匹配 ${rows.length} 地。响应日期 ${rows[0]?.responseDate||'无合格匹配'}。查询覆盖固定全窗，游标只定位本日，不改变分母。`;
 }
 function track(validation){el('validation').hidden=!validation;el('exploration').hidden=validation;el('validate-tab').setAttribute('aria-pressed',String(validation));el('explore-tab').setAttribute('aria-pressed',String(!validation));}
 function catalogue(){
  const theme=el('theme').value;el('assets').replaceChildren();
  for(const a of catalog.assets.filter(a=>theme==='all'||a.themes.includes(theme))){
   const box=document.createElement('article');box.className='rx-asset';
   const link=document.createElement('a');link.href=a.url;link.textContent=a.title;link.target='_blank';link.rel='noopener';box.append(link);
   const flags=document.createElement('p');for(const s of [a.source_type,a.availability,a.exploration_eligible?'探索可用':'仅索引',a.validation_eligible?'验证已准入':'验证未准入']){const span=document.createElement('span');span.className='rx-tag';span.textContent=s;flags.append(span);}box.append(flags);
   const desc=document.createElement('p');desc.textContent=`支持：${a.depth_support}；许可：${a.licence.name||a.licence.status}。${a.limitations.join('；')}`;box.append(desc);
   const detail=document.createElement('details'),summary=document.createElement('summary'),pre=document.createElement('pre');summary.textContent='固定版本、时间、QC 与 lineage';pre.textContent=JSON.stringify(a,null,2);detail.append(summary,pre);box.append(detail);el('assets').append(box);
  }
 }
 for(const theme of [...new Set(catalog.assets.flatMap(a=>a.themes))].sort()){const o=document.createElement('option');o.value=theme;o.textContent=theme;el('theme').append(o);}
 el('theme').addEventListener('change',catalogue);
 el('form').addEventListener('submit',e=>{e.preventDefault();run();});
 el('example').addEventListener('click',()=>{set({...E.DEFAULTS,lag:90});run();});
 el('reset').addEventListener('click',()=>{set(E.DEFAULTS);run();});
 el('export').addEventListener('click',()=>{if(!current)return;const blob=new Blob([JSON.stringify(current,null,2)],{type:'application/json'}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='climateos-relationship-query.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);});
 el('validate-tab').addEventListener('click',()=>track(true));el('explore-tab').addEventListener('click',()=>track(false));
 new MutationObserver(syncMap).observe(document.getElementById('date'),{childList:true,characterData:true,subtree:true});
 document.getElementById('freshness').textContent=`离线固定版 · ERA5 截至 ${data.cutoff} UTC · 查询窗 ${data.dates.length} 日 · 本页不连接数据源`;
 document.getElementById('check-live').hidden=true;
 document.getElementById('data-link').href=layer.url;document.getElementById('data-link').textContent='本版固定源文件';
 set(E.DEFAULTS);catalogue();run();
 window.relationshipPrototype={getResult:()=>current,getAttempts:()=>attempts,registry,catalog};
})();
