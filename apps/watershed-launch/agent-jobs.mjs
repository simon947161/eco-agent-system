// The private Sites edge authenticates access. A reserved ID prefix shares the
// existing atomic budget ledger without changing historical rows or migrations.
import * as managed from './agent-provider.mjs';
import { cap, limitedJSON } from './engine.mjs';

const ROOT = '/api/agent-jobs';
const PREFIX = '@agent/';
const uuid = /^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/i;
const terminal = new Set(['completed','partial','failed','cancelled','budget_reached']);
const json = (data, status = 200) => Response.json(data, {status, headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}});
const fail = (error, status) => json({error}, status);
const now = () => new Date().toISOString();

function validated(input) {
  const question = typeof input?.question === 'string' ? input.question.normalize('NFC').trim() : '';
  if (!uuid.test(input?.id ?? '') || !question || question.length > 4000 ||
      /[\u0000-\u0008\u000b-\u001f\u007f]/u.test(question) ||
      !Number.isSafeInteger(input.budget_cents) || input.budget_cents < 1 ||
      !Number.isSafeInteger(input.budget_cents * 10000) || input.accept_soft_limit !== true) return null;
  return {id:input.id.toLowerCase(), question, budget_cents:input.budget_cents, accept_soft_limit:true};
}

const get = (db, id) => db.prepare('SELECT * FROM watershed_runs WHERE id=?').bind(PREFIX+id).first();
const read = row => JSON.parse(row.receipt);
const publicRecord = row => {
  const {last_check, ...data} = read(row);
  return data;
};

async function save(db,row,patch,chargeReleased=false) {
  const data = {...read(row), ...patch};
  // An Agent's reported cents are provisional, not an invoice. Retain the full
  // reservation for every accepted/uncertain call; count any larger observation.
  const held = chargeReleased ? 0 : Math.max(row.held_micro_usd,(data.consumed_cents || 0)*10000);
  await db.prepare('UPDATE watershed_runs SET receipt=?,status=?,held_micro_usd=?,attempt=attempt+1 WHERE id=? AND attempt=?')
    .bind(JSON.stringify(data),data.status,held,row.id,row.attempt).run();
  return get(db,data.id);
}

function safeSession(session) {
  return typeof session?.id === 'string' && /^[a-zA-Z0-9_-]{5,160}$/.test(session.id);
}
async function attach(db,row,session,env,provider) {
  if (!safeSession(session)) throw Error('missing session');
  const confirmed = session.spend_control?.limit === read(row).budget_cents;
  let updated = await save(db,row,{session_id:session.id,status:'running',detail:confirmed?'':'spend_control_unconfirmed',budget_confirmed:confirmed,cancel_requested:!confirmed});
  if (!confirmed && read(updated).session_id && !read(updated).cancel_sent) {
    try {
      await provider.stopManaged(env,session.id,fetch);
      updated=await save(db,updated,{cancel_sent:true});
    } catch { /* Retry from durable receipt. */ }
  }
  return updated;
}

async function start(db,input,env,provider) {
  const fingerprint = JSON.stringify(input);
  const old = await get(db,input.id);
  if (old) {
    if (old.fingerprint !== fingerprint) return fail('id_payload_conflict',409);
    const previous=read(old);
    // A read-only reconciliation established both that the legacy call could
    // never be dispatched and that the provider listed no matching session.
    if (old.status !== 'needs_reconciliation' || previous.detail !== 'legacy_not_dispatched' ||
        previous.transport_version || previous.session_id || !env.OPENAI_API_KEY || !cap(env)) return json(publicRecord(old));
    const resumed={...previous,status:'submitting',detail:'',transport_version:2,last_check:now()};
    const claimed=await db.prepare('UPDATE watershed_runs SET receipt=?,status=?,attempt=attempt+1 WHERE id=? AND attempt=?')
      .bind(JSON.stringify(resumed),'submitting',old.id,old.attempt).run();
    const changed=await get(db,input.id);
    return claimed.meta.changes ? dispatch(db,changed,input,env,provider) : json(publicRecord(changed));
  }
  if (!env.OPENAI_API_KEY || !cap(env)) return fail('agent_not_configured',409);
  const created_at=now();
  const receipt = {...input,created_at,transport_version:2,status:'submitting',session_id:null,observed_status:null,turn_status:null,
    report:'',sources:[],calculations:[],usage:null,consumed_cents:null,detail:''};
  const hold=input.budget_cents*10000;
  const inserted=await db.prepare(`INSERT INTO watershed_runs
    (id,payload,fingerprint,created_at,started_at,status,receipt,held_micro_usd)
    SELECT ?,?,?,?,?,?,?,? WHERE COALESCE((SELECT SUM(held_micro_usd+estimated_micro_usd) FROM watershed_runs),0)+? <= ?
    ON CONFLICT(id) DO NOTHING`).bind(PREFIX+input.id,fingerprint,fingerprint,created_at,created_at,'submitting',JSON.stringify(receipt),hold,hold,cap(env)).run();
  let row=await get(db,input.id);
  if (!inserted.meta.changes) {
    if (!row) return fail('budget_exhausted',409);
    return row.fingerprint===fingerprint ? json(publicRecord(row)) : fail('id_payload_conflict',409);
  }
  return dispatch(db,row,input,env,provider);
}

async function dispatch(db,row,input,env,provider) {
  try {
    const session=await provider.createManaged(env,input,fetch);
    row=await attach(db,row,session,env,provider);
  } catch (error) {
    // Release only on a definitive rejection of create. Transport failures and
    // ambiguous provider responses are reconciled with metadata, never re-POSTed.
    const rejected=[400,401,403,404,422].includes(error.status);
    row=await save(db,row,{status:rejected?'failed':'needs_reconciliation',detail:rejected?'provider_rejected_'+(error.diagnostic||error.status):'create_outcome_unknown',
      ...(error.diagnostic?{provider_diagnostic:error.diagnostic}:{})},rejected);
  }
  return json(publicRecord(row),row.status==='failed'?200:202);
}

function legacyCouldNotDispatch() {
  if (typeof AbortSignal.timeout !== 'function') return true;
  // Test request construction only. This never transmits a request.
  try { new Request('https://api.openai.com/v1/agents/sessions',{method:'POST',body:'{}',redirect:'error'}); }
  catch (error) { return error instanceof TypeError && /redirect/i.test(error.message); }
  return false;
}

async function refresh(db,row,env,provider) {
  let data=read(row);
  if (terminal.has(row.status) || !env.OPENAI_API_KEY) return row;
  const elapsed = Date.now()-Date.parse(data.last_check || row.created_at);
  if (elapsed<3000 || (row.status==='submitting' && elapsed<45000)) return row;
  const checked=now();
  if (!data.session_id) {
    const matches=await provider.lookupManaged(env,data.id,fetch);
    if (matches.length!==1) return save(db,row,{last_check:checked,status:'needs_reconciliation',
      detail:matches.length?'multiple_matching_sessions':
        !data.transport_version && legacyCouldNotDispatch() ? 'legacy_not_dispatched' : 'awaiting_session_record'});
    row=await attach(db,row,matches[0],env,provider);
    data=read(row);
    if (!data.session_id) return row;
  }
  if (data.cancel_requested && !data.cancel_sent) {
    try { await provider.stopManaged(env,data.session_id,fetch); row=await save(db,row,{cancel_sent:true}); }
    catch { /* Terminal remote state may already exist. */ }
  }
  const result=await provider.inspectManaged(env,data.session_id,data,fetch);
  if (data.budget_confirmed === false) {
    if (result.status === 'completed') result.status='partial';
    result.detail='spend_control_unconfirmed';
  }
  return save(db,row,{...result,last_check:checked});
}

export async function agentApi(request,env,provider=managed) {
  const path=new URL(request.url).pathname;
  const parts=path.slice(ROOT.length).split('/').filter(Boolean);
  const db=env.DB?.withSession?.('first-primary')??env.DB;
  if (!db) return fail('storage_unavailable',503);
  try {
    if (request.method==='POST') {
      if (request.headers.get('sec-fetch-site')==='cross-site' ||
          (request.headers.has('origin') && request.headers.get('origin')!==new URL(request.url).origin)) return fail('cross_origin_denied',403);
      if (!/^application\/json(?:;|$)/i.test(request.headers.get('content-type')||'')) return fail('json_required',415);
    }
    if (!parts.length && request.method==='POST') {
      let data; try {data=validated(await limitedJSON(request,20000));} catch { /* invalid JSON */ }
      return data ? await start(db,data,env,provider) : fail('invalid_job_or_consent',400);
    }
    if (!parts.length && request.method==='GET') {
      const key_ready=Boolean(env.OPENAI_API_KEY), budget_ready=cap(env)>=10000;
      const {results}=await db.prepare("SELECT id,payload,status,created_at FROM watershed_runs WHERE id LIKE '@agent/%' ORDER BY created_at DESC,id DESC LIMIT 100").all();
      return json({configured:key_ready&&budget_ready,key_ready,budget_ready,jobs:results.map(r=>{
        const {id,question}=JSON.parse(r.payload);return {id,question,status:r.status,created_at:r.created_at};
      })});
    }
    if (!uuid.test(parts[0]||'')) return fail('unknown_job',404);
    let row=await get(db,parts[0]); if (!row) return fail('unknown_job',404);
    if (parts.length===2 && parts[1]==='cancel' && request.method==='POST') {
      let data=read(row);
      if (terminal.has(row.status)) return json(publicRecord(row));
      if (!data.session_id || !env.OPENAI_API_KEY) return fail('session_not_available',409);
      row=await save(db,row,{cancel_requested:true});
      if (!read(row).cancel_sent) {
        try { await provider.stopManaged(env,data.session_id,fetch); row=await save(db,row,{cancel_sent:true,detail:'cancel_requested'}); }
        catch { return json({...publicRecord(row),detail:'cancel_pending'},202); }
      }
      return json(publicRecord(row),202);
    }
    if (parts.length!==1 || request.method!=='GET') return fail('route_not_found',404);
    try { row=await refresh(db,row,env,provider); }
    catch (error) {
      const diagnostic = error.diagnostic || (error.name === 'TypeError' ? 'TypeError' : '');
      return json({...publicRecord(row),detail:diagnostic ? 'refresh_unavailable_' + diagnostic : 'refresh_unavailable'});
    }
    return json(publicRecord(row));
  } catch {return fail('storage_error_retry_same_id',503);}
}
