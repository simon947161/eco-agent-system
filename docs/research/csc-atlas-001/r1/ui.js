let view='all';
const edgeInView=e=>view==='all'||(view==='au'?e.b==='au':e.a!=='au'&&e.b!=='au');
const graph=()=>data.edges.filter(edgeInView);
const byID=id=>data.nodes.find(n=>n.id===id);
const titleFor=id=>zh?byID(id).zh:byID(id).en;
const statusLabel=s=>({PRIMARY_VERIFIED:t('Institution checked','机构来源已核'),SECONDARY_REPORTED:t('Secondary report','二手报告'),UNVERIFIED:t('Unverified','待核'),CONFLICT:t('Conflict','口径冲突'),NOT_IDENTIFIABLE:t('Unknown','无法识别')}[s]||s);
function panel(){
 $('scope').setAttribute('aria-label',t('Network view','关系视图'));
 $('scope').innerHTML=['all','au','other'].map((x,i)=>'<option value="'+x+'">'+[t('Global network','全球关系'),t('Australia focus','澳洲中心'),t('Beyond Australia','非澳洲关系')][i]+'</option>').join('');
 $('scope').value=view;
 $('snapshot').textContent=t('Save map PNG','保存地图 PNG');
 $('network').textContent=t('Research comparisons','研究方向')+' · '+graph().filter(e=>vis(byID(e.a))&&vis(byID(e.b))).length+t(' visible / 0 partnerships verified',' 条可见 / 已核实合作 0 条');
 $('stories').innerHTML=data.stories.map(s=>'<button data-case="'+s.id+'"><b>'+s.id.toUpperCase()+' → AU · '+esc(zh?s.zh:s.en)+'</b><small>'+esc(zh?s.out_zh:s.out_en)+'</small></button>').join('');
 $('stories').querySelectorAll('button').forEach(b=>b.onclick=()=>{view='au';filter=evFilter=layerFilter='all'; select(b.dataset.case,true); $('detail').scrollIntoView({block:'start'})});
 $('sourceTitle').textContent=t('Synthetic scenarios · click for limits','合成情景 · 点开查看限制');
 $('paths').innerHTML=graph().filter(e=>vis(byID(e.a))&&vis(byID(e.b))).map(e=>'<button data-edge="'+e.id+'">'+titleFor(e.a)+' → '+titleFor(e.b)+'</button>').join('');
 $('paths').querySelectorAll('button').forEach(b=>b.onclick=()=>{let e=graph().find(x=>x.id===b.dataset.edge);select(e.a,true);let item=$(e.id);item.open=true;item.scrollIntoView({block:'center'})});
}
$('scope').onchange=e=>{view=e.target.value;filter=evFilter=layerFilter='all';flat=view==='other';zoom=1;select(view==='other'?'es':'au',true)};
$('snapshot').onclick=()=>canvas.toBlob(b=>save('CSC-atlas.png',b,'image/png'));
function story(n){
 const s=data.stories.find(s=>s.id===n.id);if(!s)return '';
 return '<div class="study"><strong>'+t('Synthetic scenario only','仅合成情景')+'</strong><p>'+esc(zh?s.out_zh:s.out_en)+'</p>'+esc(zh?s.limit_zh:s.limit_en)+'<p>'+s.claims+'</p></div>';
}
function relationship(e){
 const r1=e.supply_claim_id;
 return '<details id="'+esc(e.id)+'"><summary>'+titleFor(e.a)+' → '+titleFor(e.b)+' · '+esc(zh?e.zh:e.en)+'</summary><p>'+t('Hypothesis · local data and permission pending','研究假设 · 本地证据与授权待核')+'<br>'+esc(e.evidence_ids.join(' / '))+'<br>'+esc(r1?e.supply_claim_id+' → '+e.demand_claim_id:byID(e.a).claim_ids.join(', ')+' → csc-au')+'</p><p>'+esc(zh?e.zh_detail:[e.variables,e.conditions,e.validation_method,e.counterexample].filter(Boolean).join(' · '))+'</p></details>';
}
