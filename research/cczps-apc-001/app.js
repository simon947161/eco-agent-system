"use strict";
const $ = id => document.getElementById(id);
const fmt = n => n == null ? '—' : Number(n).toFixed(3);
const actions = {wait:'等待', reverse:'可逆干预', commit:'持续承诺', sample:'追加观测', review:'模拟复核'};
const methods = {single:'Single Model', equal:'Equal Ensemble', minimax:'Minimax Regret', robust:'Adaptive Robust', voi:'Information Value', apc:'CCZPS APC', no_split:'消融 · 分歧', no_gate:'消融 · 门控', no_acquisition:'消融 · 获取', no_feedback:'消融 · 反馈'};
const colors=['#087869','#a15115','#6058b3'];
const labels=['双稳态','线性蓄积','滞后记忆'];
const fields={shock:['初始扰动',0,.9,.01],rate:['扰动速率',0,.45,.01],noise:['噪声标准差',.01,.25,.005],price:['观测单价',.05,2,.05],budget:['行动预算',3.4,8,.1],damage:['越界损失',1,24,1],risk:['APC 风险权重',0,1,.05]};
let data, defaults, selected='apc', serial=0;
for(const [k,[name,min,max,step]] of Object.entries(fields)){
  $('run').insertAdjacentHTML('beforebegin','<label>'+name+'<output id="o'+k+'"></output><input type="range" id="'+k+'" min="'+min+'" max="'+max+'" step="'+step+'"></label>');
}
function read(){
  const c={truth:$('truth').value,seed:Number($('seed').value)};
  for(const k in fields){
    c[k]=Number($(k).value);
    $('o'+k).textContent=c[k];
  }
  return c;
}
function pending(){
  read(); serial++; $('notice').textContent='参数已更改，点击计算情景以更新。';
  $('csv').disabled=$('json').disabled=true;
}
$('controls').oninput=pending;
function reset(){
  for(const k in defaults) $(k).value=defaults[k];
  run();
}
async function run(override=null){
  const id=++serial;
  $('notice').textContent='正在本机计算…';
  $('csv').disabled=$('json').disabled=true;
  try{
    const res=await fetch('/simulate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({case:read(),override})});
    if(!res.ok) throw Error('参数无效');
    const d=await res.json();
    if(id!==serial) return;
    data=d;
    draw();
    $('notice').textContent=override==null?'已运行 · 模拟信号':'已重算 · 反事实信号';
    $('csv').disabled=$('json').disabled=false;
  }catch(e){if(id===serial) $('notice').textContent='计算失败，请检查参数和本地服务。'}
}
function chart(r){
  const h=r.hypotheses, keys=['start','x1','x2'];
  const max=Math.max(.85,...h.flatMap(o=>keys.map(k=>o[k])))*1.08;
  const x=i=>82+i*280, y=v=>192-160*v/max;
  let s='';
  for(let j=0;j<5;j++){
    const v=j*max/4;
    s+='<path d="M55 '+y(v)+' H700" stroke="#e0e9e7"/><text x="8" y="'+(y(v)+4)+'">'+v.toFixed(2)+'</text>';
  }
  s+='<path d="M55 '+y(data.boundary)+' H700" stroke="#c45148" stroke-dasharray="5 4"/><text x="702" y="'+y(data.boundary)+'" fill="#aa3020">0.62</text>';
  for(let i=0;i<3;i++){
    const band=h.slice(3*i,3*i+3);
    const xx=j=>x(j)+(i-1)*8;
    s+='<polyline fill="none" stroke="'+colors[i]+'" stroke-width="2.5" points="'+keys.map((k,j)=>xx(j)+','+y(band[1][k])).join(' ')+'"/>';
    keys.forEach((k,j)=>{
      const v=band.map(o=>o[k]);
      s+='<path stroke="'+colors[i]+'" opacity=".38" stroke-width="5" d="M'+xx(j)+' '+y(Math.min(...v))+' V'+y(Math.max(...v))+'"/><circle cx="'+xx(j)+'" cy="'+y(v[1])+'" r="4.5" fill="'+colors[i]+'"/>';
    });
  }
  ['初始估计','第一步后','终局'].forEach((t,i)=>s+='<text x="'+x(i)+'" y="222" text-anchor="middle">'+t+'</text>');
  $('plot').innerHTML='<g font-size="13" fill="#51696d">'+s+'</g>';
  $('legend').innerHTML=labels.map((l,i)=>'<span style="color:'+colors[i]+'">● '+l+'　'+h.slice(i*3,i*3+3).filter(o=>o.risk).length+'/3 越界</span>').join('')+'<small>虚线为终局阈值</small>';
}
function draw(){
  const r=data.rows.find(row=>row.method===selected);
  $('title').textContent=methods[selected]+' · 决策路径';
  document.querySelectorAll('[data-v]').forEach(b=>b.classList.toggle('on',b.dataset.v===String(data.override??'')));
  $('stats').innerHTML=[['第一步',actions[r.first]],['收到信号',r.signal?'高':'低'],['第二步',actions[r.second]],['累计损失',fmt(r.loss)]].map(([k,v])=>'<div><small>'+k+'</small><strong>'+v+'</strong></div>').join('');
  $('why').textContent='低信号 → '+actions[r.low]+'　/　高信号 → '+actions[r.high]+'。观测净价值 '+fmt(r.sample_value)+'，复核净价值 '+fmt(r.review_value)+'。终局 '+fmt(r.x2)+(r.event?'，已越界。':'，未越界。');
  chart(r);
  const scores=o=>Object.entries(o).map(([k,v])=>actions[k]+' '+fmt(v)).join('　');
  $('audit').innerHTML='<p>初报 '+fmt(data.forecast)+' · 信号标准差 '+fmt(r.sd)+' · 来源 '+data.background.quality+' / 合成</p><p>首轮评分（越低越好） '+scores(r.scores)+'</p><p>反馈后 '+scores(r.feedback_scores)+'</p><p>行动支出（含信息） '+fmt(r.direct)+' · 延迟 '+fmt(r.delay)+' · 越界损失 '+fmt(r.event*data.case.damage)+'</p><table><thead><tr><th>模型</th><th>初值</th><th>信号似然</th><th>更新因子占比¹</th><th>终局</th></tr></thead><tbody>'+r.hypotheses.map(o=>'<tr><td>'+o.model+'</td><td>'+fmt(o.start)+'</td><td>'+fmt(o.likelihood)+'</td><td>'+fmt(o.support)+'</td><td>'+fmt(o.x2)+'</td></tr>').join('')+'</tbody></table><small>¹ 标准化似然因子，策略另有筛选或加权规则。非真实世界概率。</small>';
  $('rows').innerHTML=data.rows.map(o=>'<tr data-method="'+o.method+'" class="'+(o===r?'active':'')+'"><td><button>'+methods[o.method]+'</button></td><td>'+actions[o.first]+'</td><td>'+(o.signal?'高':'低')+'</td><td>'+actions[o.second]+'</td><td>'+fmt(o.info)+'</td><td>'+fmt(o.delay)+'</td><td>'+fmt(o.loss)+'</td><td>'+fmt(o.regret)+'</td></tr>').join('');
}
$('rows').onclick=e=>{const el=e.target.closest('[data-method]'); if(el){selected=el.dataset.method;draw();}};
$('feedback').onclick=e=>{if(e.target.dataset.v!==undefined)run(e.target.dataset.v===''?null:Number(e.target.dataset.v));};
function download(type){
  const rows=data.rows.map(r=>({...data.case,forecast:data.forecast,override:data.override,...r}));
  const keys=Object.keys(rows[0]).filter(k=>!['scores','feedback_scores','hypotheses'].includes(k));
  const body=type==='json'?JSON.stringify(data,null,2):[keys.join(','),...rows.map(r=>keys.map(k=>r[k]??'').join(','))].join('\n');
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([body],{type:type==='json'?'application/json':'text/csv'}));
  a.download='apc-'+data.case.seed+'.'+type;
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
$('run').onclick=()=>run();
$('reset').onclick=reset;
$('json').onclick=()=>download('json');
$('csv').onclick=()=>download('csv');
$('csv').disabled=$('json').disabled=true;
fetch('/dev.json').then(r=>r.json()).then(d=>{defaults=d;reset();}).catch(()=>$('notice').textContent='请从本地服务打开此页面。');
