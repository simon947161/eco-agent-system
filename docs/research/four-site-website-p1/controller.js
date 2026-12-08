/* Transaction coordinator: renderer must expose synchronous commit/rollback + discard. */
(function(root){
 'use strict';const clone=x=>structuredClone(x);
 function freeze(x){if(x&&typeof x==='object'&&!Object.isFrozen(x)){Object.freeze(x);for(const v of Object.values(x))freeze(v);}return x;}
 function create({contract,manifest,fetchSnapshot,renderer,explore,now=()=>Date.now(),notify=()=>{}}){
  const trusted=freeze(clone(manifest)),retained=new Map();let current=null,sequence=0,checkpointId=0;
  let notice={kind:'empty',cutoff:null};
  const emit=(kind,code)=>{notice={kind,code,cutoff:current?.batch.history.cutoff??null,identity:current?.identity??null,checkedAt:current?.batch.checkedAt??null};try{notify(clone(notice));}catch{/* notification must not invalidate committed state */}};
  const copyState=()=>current?clone(current):null;
  function make(verified,options={}){
   const flag=options.relationshipExplorerEnabled===true,h=verified.batch.history,prior=current;
   const oldDate=prior?.batch.history.dates[prior.cursor],cursor=Number.isInteger(options.cursor)?options.cursor:(oldDate?h.dates.indexOf(oldDate):83);
   const query=flag?clone({...trusted.defaultQuery,...(options.query??(prior?.flag?prior.query:{}))}):null;
   const attempts=flag?(options.attempts??(prior?.flag?prior.attempts:1)):0;
   const layer=clone(trusted.layer);layer.canonical_ref=verified.identity.commit;layer.url='https://github.com/simon947161/eco-agent-system/blob/'+verified.identity.commit+'/docs/research/four-site-drought/live.json';layer.valid_time={start:h.dates[0],end:h.cutoff,calendar_days:84};layer.available_time=h.evidence.receipt.retrieved_utc;
   layer.provenance={...layer.provenance,ref:verified.identity.commit,git_blob:verified.identity.blob,sha256:verified.identity.sha256};
   layer.qc='This offline candidate passed raw daily array, identity, support and content fingerprint checks; no station QC codes.';
   layer.limitations=layer.limitations.filter(x=>!x.startsWith('Four tmax values missing'));
   layer.limitations.unshift(Object.values(h.sites).reduce((n,s)=>n+s.tmax.filter(v=>v===null).length,0)+' tmax values missing in this snapshot; nulls preserved');
   const result=flag?explore(h,layer,query):null;if(result)result.session_attempt=attempts;
   return freeze({batch:clone(verified.batch),identity:clone(verified.identity),proof:clone(verified.proof),flag,cursor:Math.max(0,Math.min(83,cursor<0?0:cursor)),mapLayer:options.mapLayer??prior?.mapLayer??'soil',picked:options.picked??prior?.picked??null,query,attempts,panelResult:result,layer,labels:{cutoff:h.cutoff,source:h.source,receiptSha:h.receiptSha},cacheIdentity:`schema1:${verified.identity.commit}:${verified.identity.blob}:explorer=${flag}`,queryIdentity:flag?JSON.stringify(query):null});
  }
  async function transact(candidate,ticket){
   let tx;
   try{tx=await renderer.prepare(candidate);if(ticket!==sequence){tx.discard();return {status:'SUPERSEDED'};}
    try{const returned=tx.commit();if(returned&&typeof returned.then==='function')throw Error('ASYNC_COMMIT_FORBIDDEN');}
    catch(error){tx.rollback();tx.discard();throw error;}
    current=candidate;emit('ready','COMMITTED');try{tx.cleanup?.();}catch{/* old view cleanup is not transaction state */}return {status:'COMMITTED',identity:clone(current.identity)};
   }catch(error){if(tx&&ticket!==sequence)tx.discard();if(ticket===sequence)emit('failure',error.message);return {status:ticket===sequence?'REJECTED':'SUPERSEDED',reason:error.message};}
  }
  async function update(ref,options={}){
   const ticket=++sequence;
   try{const packet=await fetchSnapshot(ref),verified=await contract.validatePacket(packet,trusted);if(ticket!==sequence)return {status:'SUPERSEDED'};
    const t=Date.parse(verified.batch.checkedAt),age=now()-t;contract.need(age>=-5*60_000&&age<=36*3600_000,'STALE_OR_FUTURE_CHECK');
    if(current){contract.need(verified.batch.history.cutoff>=current.batch.history.cutoff,'REGRESSING_CUTOFF');contract.need(t>=Date.parse(current.batch.checkedAt),'REGRESSING_CHECK');contract.need(t!==Date.parse(current.batch.checkedAt)||verified.identity.blob===current.identity.blob,'SAME_TIME_CHANGED_CONTENT');}
    return await transact(make(verified,options),ticket);
   }catch(error){if(ticket===sequence)emit(error.message==='STALE_OR_FUTURE_CHECK'?'stale':'failure',error.message);return {status:ticket===sequence?'REJECTED':'SUPERSEDED',reason:error.message};}
  }
  function checkpoint(){if(!current)throw Error('NO_VERIFIED_STATE');const id='offline-checkpoint-'+(++checkpointId);retained.set(id,current);while(retained.size>3)retained.delete(retained.keys().next().value);return id;}
  async function restore(id){const saved=retained.get(id);if(!saved){emit('failure','UNKNOWN_CHECKPOINT');return {status:'REJECTED',reason:'UNKNOWN_CHECKPOINT'};}const result=await transact(saved,++sequence);if(result.status==='COMMITTED')emit('restored','EXACT_OFFLINE_CHECKPOINT');return result;}
  function observeView(view){
   if(!current)return;const candidate=clone(current);
   contract.need(Number.isInteger(view.cursor)&&view.cursor>=0&&view.cursor<84,'CURSOR');contract.need(['soil','deficit','rain','wind','mslp','vpd'].includes(view.mapLayer),'MAP_LAYER');contract.need(view.picked===null||['dinner-plain','batlow','tumut','wagga'].includes(view.picked),'MAP_SITE');
   candidate.cursor=view.cursor;candidate.mapLayer=view.mapLayer;candidate.picked=view.picked;
   if(candidate.flag){contract.need(Number.isInteger(view.attempts)&&view.attempts>=candidate.attempts&&view.attempts<=20,'QUERY_BUDGET');
    const changed=JSON.stringify(view.query)!==JSON.stringify(candidate.query)||view.attempts!==candidate.attempts;
    if(changed){contract.need(view.attempts>candidate.attempts,'QUERY_WITHOUT_ATTEMPT');candidate.query=clone(view.query);candidate.attempts=view.attempts;candidate.panelResult=explore(candidate.batch.history,candidate.layer,candidate.query);candidate.panelResult.session_attempt=view.attempts;candidate.queryIdentity=JSON.stringify(candidate.query);}
    contract.need(JSON.stringify(view.panelResult)===JSON.stringify(candidate.panelResult),'PANEL_RESULT_MISMATCH');
   }
   ++sequence;current=freeze(candidate);
  }
  return {update,checkpoint,restore,observeView,state:copyState,status:()=>clone(notice),manifest:()=>clone(trusted)};
 }
 root.SafeController={create};if(typeof module!=='undefined')module.exports=root.SafeController;
})(globalThis);
