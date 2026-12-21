/* Public metadata research. All HTTP requests start with a reviewed preset or a DOI
   returned by that preset. The component never reads ledger, note or site inputs. */
(function (root, build) {
  'use strict';
  const api = build();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (root) {
    root.WatershedPublicResearch = api;
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => api.mountAll());
    else api.mountAll();
  }
})(typeof window === 'object' ? window : null, function () {
  'use strict';
  const BASE = 'https://api.crossref.org/works';
  const RIGHTS = 'https://www.crossref.org/documentation/retrieve-metadata/rest-api/';
  const STORAGE = 'climateos.public-research.notes.v1';
  const DOI = /^10\.\d{4,9}\/[^\s<>]{1,220}$/iu;
  // Correspond to the sector IDs used by WatershedLedger. Industry and irrigation
  // retain the private engine's fixed discovery keywords and title screening.
  const topics = {
    factory: {zh:'工厂 · 制冷与余热回收', en:'Factory · refrigeration and heat recovery',
      words:'industrial waste heat recovery refrigeration', domain:/industrial.{0,24}heat|waste heat|refrigera/i,
      method:/recover|refrigera|reuse/i, gapZh:'缺少同班次的流量、温度和实际用热需求。',gapEn:'Matched shift flow rates, temperatures and heat demand are missing.'},
    farm: {zh:'农场 · 灌溉与回流水', en:'Farm · irrigation and return flows',
      words:'irrigation return flow water withdrawals', domain:/\bwater\b|river|irrigat|streamflow|aquifer|watershed/i,
      method:/irrigat|withdrawal|return flow|water balance/i,gapZh:'缺少同期取水、回流和下游流量。',gapEn:'Matched withdrawals, return flows and downstream discharge are missing.'},
    fishery: {zh:'渔场 · 池塘曝气与溶解氧', en:'Fish farm · pond aeration and dissolved oxygen',
      words:'fish pond aeration dissolved oxygen',domain:/pond|aquacultur|fish|shrimp/i,method:/aerat|dissolved oxygen/i,
      gapZh:'缺少本池塘同期的溶解氧、温度和曝气用电。',gapEn:'Matching pond oxygen, temperature and aerator electricity readings are missing.'},
    forest: {zh:'林场 · 采伐机械与燃料',en:'Forestry · harvesting machinery and fuel',
      words:'forest harvesting machinery fuel consumption',domain:/\bforest(?:ry)?\b|logging|wood harvest|timber harvest|harvester|forwarder/i,
      method:/machiner|machine|diesel|fuel consumption|decarbon|energy use/i,
      gapZh:'缺少可比地形、设备、作业量和同期燃料记录。',gapEn:'Comparable terrain, machinery, harvest output and fuel records are missing.'}
  };
  // Actual singleton responses, retrieved with the public REST API. Only basic
  // bibliographic metadata is retained, never abstracts or full text.
  const retained = {
    factory:['10.1016/j.egypro.2019.01.620','Study of a novel hybrid refrigeration system for industrial waste heat recovery',2019,'journal-article','Elsevier BV','2026-11-29T20:58:40Z'],
    farm:['10.2166/nh.2020.156','Effect of ENSO-based upstream water withdrawals for irrigation on downstream water withdrawals',2020,'journal-article','Elsevier BV','2026-11-29T20:58:46Z'],
    fishery:['10.1111/jwas.12469','Dissolved Oxygen and Aeration in Ictalurid Catfish Aquaculture',2017,'journal-article','Wiley','2026-11-29T20:58:50Z'],
    forest:['10.14214/df.388','Decarbonizing forest machinery of wood harvesting in Finland',2026,'journal-article','Finnish Society of Forest Science','2026-11-29T20:58:54Z']
  };
  const approved = new WeakMap(), mounted = new WeakMap();
  function preset(id) {
    if (!Object.hasOwn(topics,id)) throw Error('unknown_public_topic');
    return topics[id];
  }
  const clean = (s,max) => typeof s === 'string' ? s.replace(/<[^>]*>/g,'').trim().slice(0,max) : '';
  const sourceUrl = doi => BASE + '/' + encodeURIComponent(doi);
  function record(item) {
    const doi=item?.DOI, title=clean(item?.title?.[0],220);
    if (typeof doi !== 'string' || !DOI.test(doi) || !title) return null;
    const year=item.published?.['date-parts']?.[0]?.[0];
    return {doi:doi.toLowerCase(),title,year:Number.isInteger(year)?year:null,
      type:clean(item.type,100),publisher:clean(item.publisher,200)};
  }
  function cached(id) {
    const [doi,title,year,type,publisher,retrievedAt]=retained[id];
    return {doi,title,year,type,publisher,retrievedAt};
  }
  function urls(id) {
    return BASE + '?' + new URLSearchParams({'query.title':preset(id).words,rows:'16',select:'DOI,title,published,type'});
  }
  function discovery(id,mode,candidates,retrievedAt,extra={}) {
    const result={sector:id,query:preset(id).words,status:mode,candidates,retrievedAt,...extra};
    approved.set(result,{id,dois:new Set(candidates.map(c=>c.doi))});
    return result;
  }
  function snapshot(id,reason='selected') {
    preset(id);
    const item=cached(id);
    return discovery(id,'snapshot',[item],item.retrievedAt,{reason,source:sourceUrl(item.doi)});
  }
  function screen(id,items) {
    const topic=preset(id),seenDOI=new Set(),seenTitle=new Set(),candidates=[];
    let examined=0,excluded=0,duplicates=0,qualified=0;
    for (const item of items.slice(0,16)) {
      examined++;
      const r=record(item),key=r?.title.toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
      if (!r||!topic.domain.test(key)||!topic.method.test(key)) { excluded++;continue; }
      if (seenDOI.has(r.doi)||seenTitle.has(key)) { duplicates++;continue; }
      seenDOI.add(r.doi);seenTitle.add(key);qualified++;
      if (candidates.length<4) candidates.push(r);
    }
    return {candidates,screening:{examined,excluded,duplicates,qualified,shown:candidates.length}};
  }
  async function read(url,{signal,fetcher=globalThis.fetch,timeout=9000}={}) {
    if (signal?.aborted) throw Error('cancelled');
    const controller=new AbortController();
    const abort=()=>controller.abort();
    signal?.addEventListener('abort',abort,{once:true});
    const timer=setTimeout(abort,timeout);
    try {
      const res=await fetcher(url,{headers:{Accept:'application/json'},credentials:'omit',referrerPolicy:'no-referrer',
        mode:'cors',redirect:'error',signal:controller.signal});
      if (!res.ok) throw Error('HTTP '+res.status);
      const json=await res.json();
      if (json?.status!=='ok'||!json.message) throw Error('invalid_metadata');
      if (signal?.aborted) throw Error('cancelled');
      return json.message;
    } finally {
      clearTimeout(timer);signal?.removeEventListener('abort',abort);
    }
  }
  function reason(err) {
    return /^HTTP \d{3}$/.test(err?.message)?err.message:'source_unavailable';
  }
  async function search(id,options={}) {
    const url=urls(id);
    try {
      const message=await read(url,options);
      if (!Array.isArray(message.items)) throw Error('invalid_metadata');
      const {candidates,screening}=screen(id,message.items);
      return discovery(id,candidates.length?'live':'empty',candidates,new Date().toISOString(),{source:url,screening});
    } catch(err) {
      if (options.signal?.aborted) return {status:'cancelled'};
      return snapshot(id,reason(err));
    }
  }
  async function check(result,doi,options={}) {
    const scope=approved.get(result);
    if (!scope?.dois.has(doi)) throw Error('not_a_candidate');
    const id=scope.id, source=sourceUrl(doi);
    const common={kind:'crossref_metadata',sector:id,query:topics[id].words,doi,source,rights:RIGHTS,
      searchStatus:result.status,searchRetrievedAt:result.retrievedAt,gap:{zh:topics[id].gapZh,en:topics[id].gapEn}};
    try {
      const item=record(await read(source,options));
      if (item?.doi!==doi) return {...common,status:'mismatch'};
      return {...common,...item,status:'live',retrievedAt:new Date().toISOString()};
    } catch(err) {
      if (options.signal?.aborted) return {status:'cancelled'};
      const item=cached(id);
      if (item.doi===doi) return {...common,...item,status:'snapshot',reason:reason(err)};
      return {...common,status:'unavailable',reason:reason(err)};
    }
  }
  function listSaved(storage) {
    const raw=storage.getItem(STORAGE);
    const values=raw?JSON.parse(raw):[];
    if (!Array.isArray(values)) throw Error('invalid_notebook');
    return values.filter(x=>x&&x.kind==='crossref_metadata'&&Object.hasOwn(topics,x.sector)&&
      ['live','snapshot'].includes(x.status)&&typeof x.doi==='string'&&DOI.test(x.doi)&&typeof x.title==='string');
  }
  function save(storage,note) {
    const existing=listSaved(storage).filter(x=>!(x.sector===note.sector&&x.doi===note.doi));
    storage.setItem(STORAGE,JSON.stringify([note,...existing]));
  }
  function mount(target,options={}) {
    if (!target) return;
    const lang=(options.lang||target.dataset.language||document.documentElement.lang||'zh').startsWith('en')?'en':'zh';
    const upstream=mounted.get(target);
    if (upstream&&upstream.lang===lang) {
      if (options.sector) upstream.setSector(options.sector);
      return upstream;
    }
    upstream?.destroy();target.replaceChildren();
    const say=(zh,en)=>lang==='zh'?zh:en;
    const el=(tag,txt)=>{const n=document.createElement(tag);if (txt!==undefined)n.textContent=txt;return n;};
    function button(txt,fn){const b=el('button',txt);b.type='button';b.addEventListener('click',fn);return b;}
    function link(txt,url){const a=el('a',txt);a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a;}
    const heading=el('h2',say('公开研究资料','Public research sources'));
    const label=el('label',say('公开检索主题 ','Public search topic ')),select=el('select');
    Object.entries(topics).forEach(([id,t])=>{const o=el('option',t[lang]);o.value=id;select.append(o);});
    label.append(select);
    const keywords=el('p'),status=el('p'),results=el('div'),notebook=el('details');
    status.setAttribute('role','status');status.setAttribute('aria-live','polite');
    const summary=el('summary',say('本机保存的公开题录','Public records saved on this device')),saved=el('ul');
    notebook.append(summary,saved);
    const control=el('div');control.className='pr-actions';
    const find=button(say('检索 Crossref','Search Crossref'),()=>start(false));
    const archive=button(say('查看留存题录','Browse saved source snapshot'),()=>start(true));
    let active=null,sequence=0;
    const cancel=button(say('取消请求','Cancel request'),()=>{stop();status.textContent=say('请求已取消。','Request cancelled.');});
    control.append(find,archive,cancel);
    const policy=el('small');policy.append(say('范围：仅题录，无模型调用。','Coverage: bibliographic metadata only. No model calls. '),
      link(say('元数据使用说明','Metadata reuse terms'),RIGHTS));
    target.append(heading,label,keywords,control,status,results,notebook,policy);
    function stop(){sequence++;active?.abort();active=null;find.disabled=false;cancel.hidden=true;}
    function setSector(id) {
      if(!Object.hasOwn(topics,id)) return;
      stop();select.value=id;results.replaceChildren();status.textContent='';
      keywords.textContent=say('发往 Crossref 的内容仅为公开检索词：','Only these public search terms go to Crossref: ')+topics[id].words+
        say('。核查候选时仅发送所选 DOI。','. Checking a candidate sends only its DOI.');
    }
    function drawSaved() {
      saved.replaceChildren();
      try {
        const notes=listSaved(window.localStorage);
        if (!notes.length) saved.append(el('li',say('尚无已存条目。','No saved records yet.')));
        for (const n of notes) {
          const row=el('li');row.append(link(n.title,sourceUrl(n.doi)), ' · '+n.doi+' · '+n.retrievedAt+' · '+
            (n.status==='live'?say('在线核对','checked online'):say('留存记录','retained snapshot')));saved.append(row);
        }
      } catch { saved.append(el('li',say('无法读取本机存储。仍可下载题录。','Local storage is unavailable. You can still download records.'))); }
    }
    function describe(note) {
      if (note.status==='live') return say('已从 Crossref 核对 DOI 原记录。','DOI matched the original Crossref record online.');
      if (note.status==='snapshot') return say('实时核查未完成；以下为此前获取的同一 DOI 原记录。','Live check did not complete. Showing the retained original record for this DOI.');
      return note.status==='mismatch'?say('返回的 DOI 或题名不匹配，未采纳记录。','Returned metadata did not match; record excluded.'):
        say('原记录暂不可查，且本机无此 DOI 的留存记录。','Original record unavailable; no retained copy for this DOI.');
    }
    function download(note) {
      const url=URL.createObjectURL(new Blob([JSON.stringify(note,null,2)+'\n'],{type:'application/json'}));
      const a=el('a');a.href=url;a.download='climateos-public-research-'+note.sector+'.json';a.click();
      setTimeout(()=>URL.revokeObjectURL(url),1000);
    }
    async function verify(result,doi,detail) {
      stop();const token=sequence;active=new AbortController();cancel.hidden=false;find.disabled=true;
      status.textContent=say('正在核查所选 DOI…','Checking the selected DOI…');
      const note=await check(result,doi,{signal:active.signal});
      if (token!==sequence)return;
      stop();status.textContent=describe(note);detail.replaceChildren();
      if (!['live','snapshot'].includes(note.status))return;
      const dl=el('p');dl.append(link(note.title,note.source),' · '+note.doi+' · '+(note.year??'—')+' · '+note.publisher);
      const meta=el('p',say('来源：Crossref；原记录获取时间（UTC）：','Source: Crossref. Original record retrieved (UTC): ')+note.retrievedAt);
      const gap=el('p',say('现场证据缺口：','Site evidence gap: ')+note.gap[lang]);
      const saveButton=button(say('保存到本机手记','Save to this notebook'),()=>{
        try {
          save(window.localStorage,note);drawSaved();notebook.open=true;
          document.dispatchEvent(new CustomEvent('watershed:public-record-saved',{detail:note}));
          status.textContent=say('已保存到此浏览器。','Saved in this browser.');
        } catch {status.textContent=say('本机存储不可写。可下载 JSON。','Cannot save on this device. Download the JSON instead.');}
      });
      detail.append(dl,meta,gap,saveButton,' ',button(say('下载题录 JSON','Download record JSON'),()=>download(note)));
    }
    async function start(offline) {
      stop();const token=sequence,sector=select.value;results.replaceChildren();
      active=new AbortController();cancel.hidden=offline;find.disabled=true;
      status.textContent=say('正在筛选题录…','Screening titles…');
      const found=offline?snapshot(sector):await search(sector,{signal:active.signal});
      if(token!==sequence)return;
      stop();
      const caption=found.status==='live'?say('在线检索。','Live search. '):
        found.status==='empty'?say('在线检索完成，未找到符合条件的题录。','Live search completed. No titles passed screening. '):
        offline?say('留存题录。','Retained source snapshot. '):say('在线检索未完成，显示留存题录。','Live search unavailable; showing a retained source snapshot. ');
      status.textContent=caption+found.retrievedAt+' UTC';
      if (found.screening)results.append(el('p',say('查看 / 符合 / 展示：','Examined / qualifying / shown: ')+
        [found.screening.examined,found.screening.qualified,found.screening.shown].join(' / ')));
      const list=el('ul'),detail=el('div');
      for(const c of found.candidates){
        const row=el('li');row.append(el('strong',c.title),' · '+(c.year??'—')+' · '+c.doi+' ',
          button(say('核查 DOI 原记录','Check original DOI record'),()=>verify(found,c.doi,detail)));list.append(row);
      }
      results.append(list,detail);
    }
    select.addEventListener('change',()=>setSector(select.value));
    const initialSector=options.sector??target.dataset.sector;
    setSector(Object.hasOwn(topics,initialSector)?initialSector:'factory');drawSaved();
    const instance={lang,setSector,destroy(){stop();mounted.delete(target);}};
    mounted.set(target,instance);return instance;
  }
  function mountAll(){document.querySelectorAll('[data-watershed-public-research]').forEach(n=>mount(n));}
  return Object.freeze({search,snapshot,check,screen,mount,mountAll,save,listSaved,
    sectors:Object.freeze(Object.keys(topics)),rights:RIGHTS});
});
