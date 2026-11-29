/* Three-month storage screening and a deliberately opt-in public contribution. */
(function (root, factory) {
  'use strict';
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (root.document) api.mount(root.document, root.location);
})(typeof window === 'object' ? window : globalThis, function () {
  'use strict';

  const sample = {
    capacity:25, headroom:4, opening:12, reserve:3,
    months:[
      {inflow:7,demand:5,environment:2,loss:1},
      {inflow:1,demand:5,environment:2,loss:1},
      {inflow:2,demand:5,environment:2,loss:1}
    ]
  };
  const storeLabels = {
    capacity:['物理可用库容（剔除死库容），ML','Usable capacity above dead storage, ML'],
    headroom:['情景预留的空库容，ML','Space kept empty in this scenario, ML'],
    opening:['实际用于试算的期初蓄水，ML','Assumed usable opening storage, ML'],
    reserve:['期末目标保有量，ML','Target closing reserve, ML']
  };
  const monthLabels = {
    inflow:['有效入流','Inflow to storage'],demand:['供水需求','Supply demand'],
    environment:['生态下泄','Environmental release'],loss:['蒸发与渗漏等损失','Evaporation and other losses']
  };
  const kinds = {observation:['公开观察','Public observation'],plan:['规划或开放数据','Plan or open dataset'],
    replicate:['独立复算','Independent calculation'],code:['代码或方法改进','Code or method improvement']};
  const scopes = {household:['家庭','Household'],factory:['工厂','Factory'],farm:['农场','Farm'],
    fishery:['渔场','Fish farm'],forest:['林场','Working forest'],catchment:['整个流域','Catchment']};
  const repo = 'https://github.com/simon947161/eco-agent-system/issues/new';

  function volume(value, key) {
    if (!['number','string'].includes(typeof value) || String(value).trim() === '') throw Error(key);
    const number = Number(value);
    if (!Number.isFinite(number) || number < 0 || number > 1e9) throw Error(key);
    return number;
  }

  function planStorage(input) {
    const {capacity,headroom,opening,reserve} = Object.fromEntries(
      Object.keys(storeLabels).map(k=>[k,volume(input?.[k],k)]));
    if (headroom > capacity) throw Error('headroom-above-capacity');
    const ceiling = capacity-headroom;
    if (opening > ceiling) throw Error('opening-above-ceiling');
    if (reserve > ceiling) throw Error('reserve-above-ceiling');
    if (!Array.isArray(input.months) || input.months.length !== 3) throw Error('months');
    const months = input.months.map(month=>Object.fromEntries(
      Object.keys(monthLabels).map(k=>[k,volume(month?.[k],k)])));
    let stock = opening, totalUnmet = 0, totalSurplus = 0;
    const trajectory = months.map(({inflow,demand,environment,loss})=>{
      const start = stock;
      const netNeed = demand + environment + loss - inflow;
      const rawClose = start - netNeed;
      const unmet = Math.max(0,-rawClose), surplus = Math.max(0,rawClose-ceiling);
      stock = Math.min(ceiling,Math.max(0,rawClose));
      totalUnmet += unmet;
      totalSurplus += surplus;
      return {start,close:stock,unmet,surplus,netNeed};
    });
    let required = reserve;
    const requiredByMonth = new Array(months.length);
    for (let i=trajectory.length-1;i>=0;i--) {
      required = Math.max(0,required + trajectory[i].netNeed);
      requiredByMonth[i] = required;
    }
    const dry = {amount:0,start:null,end:null};
    let running = 0, start = 0;
    trajectory.forEach((row,i)=>{
      if (running <= 0) { running=0; start=i; }
      running += row.netNeed;
      if (running>dry.amount) Object.assign(dry,{amount:running,start,end:i});
    });
    const tolerance = Math.max(1,capacity,...requiredByMonth) * Number.EPSILON * 16;
    const constrainedMonth = requiredByMonth.findIndex(x=>x>ceiling+tolerance);
    return {ceiling,requiredByMonth,minimumOpening:constrainedMonth < 0?required:null,
      constrainedMonth,trajectory,totalUnmet,totalSurplus,dry,close:stock,closingGap:Math.max(0,reserve-stock)};
  }

  function contributionDraft(input, english=false) {
    if (!Object.hasOwn(kinds,input.kind) || !Object.hasOwn(scopes,input.scope)) throw Error('category');
    const value = (key,limit)=>{
      if (typeof input[key] !== 'string') throw Error(key);
      const str=input[key].trim();
      if (!str || str.length>limit) throw Error(key);
      return str;
    };
    const claim=value('claim',600), source=value('source',500), method=value('method',550);
    const lang = english ? 1 : 0;
    const title = '[' + kinds[input.kind][lang] + '] ' + scopes[input.scope][lang] + ' · ' + claim.replace(/\s+/g,' ').slice(0,80);
    const field=(heading,text)=>'## '+heading+'\n'+text;
    const body=[field(english?'Scope':'范围',scopes[input.scope][lang]),field(english?'Question or claim':'问题或观察',claim),
      field(english?'Public source and reuse terms':'公开来源与许可',source),
      field(english?'Reproduction steps, limitations and intended use':'复核方法、缺项与用途',method),
      english?'Submitted for public review. Environmental effects await independent checking.':'提交供公开复核。环境效果仍须独立核验。'].join('\n\n');
    return {title,body};
  }

  function mount(doc, location) {
    const en=new URLSearchParams(location.search).get('lang')==='en', index=en?1:0;
    const t=(zh,english)=>en?english:zh, el=id=>doc.getElementById(id);
    const number=n=>new Intl.NumberFormat(en?'en-AU':'zh-CN',{maximumFractionDigits:3}).format(n);
    doc.documentElement.lang=en?'en':'zh-CN';
    doc.title=t('流域共建','Participate in the watershed')+' · ClimateOS';
    if(en){
      for(const node of doc.querySelectorAll('[data-en]'))node.textContent=node.dataset.en;
      for(const node of doc.querySelectorAll('[data-placeholder-en]'))node.placeholder=node.dataset.placeholderEn;
      for(const a of doc.querySelectorAll('a.local')){const u=new URL(a.href);u.searchParams.set('lang','en');a.href=u;}
    }
    for(const [id,lang] of [['zh-link','zh'],['en-link','en']]){
      const link=el(id); link.href='?lang='+lang+location.hash;
      if(lang===(en?'en':'zh'))link.setAttribute('aria-current','true');
    }
    el('copy-feed').addEventListener('click',async()=>{
      const address=new URL('/updates.atom',location.origin).href;
      try {
        await navigator.clipboard.writeText(address);
        el('feed-status').textContent=t('已复制，可粘贴到订阅阅读器。','Address copied. Paste it into your feed reader.');
      } catch {
        el('feed-status').textContent=address;
      }
    });
    function append(tag,parent,text){
      const item=doc.createElement(tag); if(text!==undefined)item.textContent=text;
      parent.append(item); return item;
    }
    function field(parent,id,label,value){
      const inp=append('input',parent);Object.assign(inp,{id,value,type:'number',min:'0',max:'1000000000',step:'any',required:true});
      inp.setAttribute('aria-label',label);return inp;
    }
    for(const [key,labels] of Object.entries(storeLabels)){
      const label=append('label',el('storage-fields'));append('span',label,labels[index]);
      field(label,key,labels[index],sample[key]);
    }
    for(const [i,month] of sample.months.entries()){
      const tr=append('tr',el('months')),caption=t('月 '+(i+1),'Month '+(i+1));
      append('th',tr,caption).scope='row';
      for(const key of Object.keys(month)){
        const td=append('td',tr); field(td,'month-'+i+'-'+key,caption+' · '+monthLabels[key][index]+' · ML',month[key]);
      }
    }
    function read(){
      return {...Object.fromEntries(Object.keys(storeLabels).map(k=>[k,el(k).value])),
        months:sample.months.map((m,i)=>Object.fromEntries(Object.keys(m).map(k=>[k,el('month-'+i+'-'+k).value])))};
    }
    function renderResult(){
      const output=el('results');output.replaceChildren();
      try{
        const r=planStorage(read()),n=number;
        append('h3',output,r.minimumOpening===null?t('在给定库容内无法满足这组三个月的要求','The three-month requirements exceed usable storage'):
          t('满足三个月需求与期末储备，期初至少需要 '+n(r.minimumOpening)+' ML','Minimum opening storage for all three months and the closing reserve: '+n(r.minimumOpening)+' ML'));
        if(r.constrainedMonth!==-1){const i=r.constrainedMonth;append('p',output,t('第 '+(i+1)+' 个月开始需要 '+n(r.requiredByMonth[i])+' ML，可容纳 '+n(r.ceiling)+' ML。','Month '+(i+1)+' needs '+n(r.requiredByMonth[i])+' ML at opening, against a working ceiling of '+n(r.ceiling)+' ML.'));}
        append('p',output,t('按填写的期初蓄水逐月推算，三个月末依次剩余 ','With the opening volume entered, the successive closing volumes are ')+r.trajectory.map(p=>n(p.close)+' ML').join(' → ')+t('。','.'));
        append('p',output,t('未满足支出合计 '+n(r.totalUnmet)+' ML，期末保有量缺口 '+n(r.closingGap)+' ML，超出上限的余水合计 '+n(r.totalSurplus)+' ML。','Unmet outflows total '+n(r.totalUnmet)+' ML, the closing reserve is short by '+n(r.closingGap)+' ML, and '+n(r.totalSurplus)+' ML exceeds the ceiling in total.'));
        if(r.dry.amount>0)append('p',output,t('累计净缺水最多的时段为第 '+(r.dry.start+1)+' 至 '+(r.dry.end+1)+' 月，这段支出超过入流 '+n(r.dry.amount)+' ML。','The largest cumulative drawdown is '+n(r.dry.amount)+' ML across months '+(r.dry.start+1)+'–'+(r.dry.end+1)+'.'));
      } catch(error) {
        const messages={
          'headroom-above-capacity':t('预留空库容超过物理可用库容。','Reserved empty space exceeds usable capacity.'),
          'opening-above-ceiling':t('期初蓄水加预留空库容超过物理可用库容。请核对两者。','Opening storage and reserved empty space exceed usable capacity. Check both values.'),
          'reserve-above-ceiling':t('期末保有量加预留空库容超过可用库容。','Closing reserve plus reserved empty space exceeds usable capacity.')
        };
        append('p',output,messages[error.message]||t('请为每个水量填入 0 至 10 亿之间的有效数字。','Enter a valid volume from zero to one billion ML for each field.')).className='error';
      }
    }
    el('balance-form').addEventListener('submit',event=>{event.preventDefault();renderResult();});
    el('balance-form').addEventListener('input',()=>{el('results').textContent=t('参数已修改。点“计算这个情景”更新结果。','Inputs changed. Calculate the scenario to update the result.');});
    el('reset-water').addEventListener('click',()=>{
      for(const k of Object.keys(storeLabels))el(k).value=sample[k];
      sample.months.forEach((m,i)=>Object.keys(m).forEach(k=>el('month-'+i+'-'+k).value=m[k]));renderResult();
    });
    renderResult();
    for(const [id,options] of [['kind',kinds],['scope',scopes]]){
      for(const [value,labels] of Object.entries(options))append('option',el(id),labels[index]).value=value;
    }
    let draft=null;
    function clearConsent(){
      draft=null;el('draft-review').hidden=true;el('public-permission').checked=false;
      el('issue-link').hidden=true;el('issue-link').removeAttribute('href');
    }
    el('contrib-form').addEventListener('input',clearConsent);
    el('contrib-form').addEventListener('submit',event=>{
      event.preventDefault();clearConsent();
      const values=Object.fromEntries(['kind','scope','claim','source','method'].map(k=>[k,el(k).value]));
      try { draft=contributionDraft(values,en); }
      catch(error){const node=el(error.message);if(node){node.setCustomValidity(t('请填写这一栏的有效内容。','Enter content for this field.'));node.reportValidity();node.setCustomValidity('');}return;}
      el('draft-text').textContent=draft.title+'\n\n'+draft.body;el('draft-review').hidden=false;
      el('draft-review').scrollIntoView({block:'nearest'});el('public-permission').focus({preventScroll:true});
    });
    el('public-permission').addEventListener('change',()=>{
      const a=el('issue-link');
      if(!el('public-permission').checked||!draft){a.hidden=true;a.removeAttribute('href');return;}
      const u=new URL(repo);u.searchParams.set('title',draft.title);u.searchParams.set('body',draft.body);
      a.href=u.href;a.hidden=false;
    });
  }
  return {planStorage,contributionDraft,mount,sample};
});
