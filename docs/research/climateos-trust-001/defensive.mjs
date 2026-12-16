// OFFLINE SYNTHETIC ASSERTIONS ONLY. No executor, account, connector or token.
// Reuses PR209 public RFC8032 fixture keys, NOT keys fit for real authentication.
import {bytes, sha, envelope, verifyEnvelope, append, checkpoint, verifyLog} from './.cache/evidence.mjs';
export {bytes, sha, checkpoint, verifyLog};
export const PROFILE = 'climateos.synthetic.evidence.v1';
export const POLICY = 'synthetic-policy-v1';
const integer = x => Number.isSafeInteger(x) && x >= 0 && !Object.is(x, -0);
const digest = x => sha(bytes(x));
const result = (status, reason) => ({status, reason, scientific_admission:'PENDING', physical_truth:'NOT_ESTABLISHED'});
export const registry = () => ({
  'public-test-0': {algorithm:'Ed25519', from:100, until:300, revokedAt:null, compromiseAt:null},
  'public-test-1': {algorithm:'Ed25519', from:200, until:600, revokedAt:null, compromiseAt:null}
});

export function issue(payload, issuedAt=200, keyIndex=0) {
  return envelope({profile:PROFILE, policy:POLICY, algorithm:'Ed25519', hash_algorithm:'sha-256',
    issued_at:issuedAt, content:payload, content_digest:digest(payload)}, keyIndex);
}

// The verifier supplies anchors from a separate, pre-pinned fixture map.
// This is NOT a TSA, certificate, external witness or trustworthy wall clock.
export function verifyEvidence(e, {now, keys=registry(), historical=false, anchors=new Map()}={}) {
  try {
    if(!integer(now)) return result('REJECT','INVALID_VERIFIER_TIME');
    const p = verifyEnvelope(e);
    if(p.profile!==PROFILE || p.policy!==POLICY || p.algorithm!=='Ed25519' || p.hash_algorithm!=='sha-256')
      return result('REJECT','UNSUPPORTED_PROFILE_OR_ALGORITHM');
    const k=keys[e.key_id];
    if(!k || k.algorithm!==p.algorithm) return result('REJECT','UNTRUSTED_KEY');
    if(!integer(k.from)||!integer(k.until)||k.from>=k.until ||
       ![k.revokedAt,k.compromiseAt].every(t=>t===null || integer(t))) return result('REJECT','INVALID_KEY_POLICY');
    if(!integer(p.issued_at)||p.issued_at>now || digest(p.content)!==p.content_digest)
      return result('REJECT','INVALID_CONTENT_OR_TIME');
    let at=now;
    if(historical) {
      const anchor=anchors.get(digest(e));
      if(!anchor || anchor.domain!=='SYNTHETIC_PINNED_WITNESS' || !integer(anchor.at) ||
         anchor.at>now || anchor.at<p.issued_at) return result('HOLD','NO_VALID_INDEPENDENT_TIME');
      at=anchor.at;
    }
    if(p.issued_at<k.from || p.issued_at>=k.until || at<k.from || at>=k.until)
      return result('REJECT','KEY_OUTSIDE_VALIDITY');
    // Conservative: a recorded administrative revocation also invalidates at/after its time.
    if(k.revokedAt!==null && at>=k.revokedAt) return result('REJECT','REVOKED');
    if(k.compromiseAt!==null && at>=k.compromiseAt) return result('REJECT','COMPROMISED');
    return result(historical?'SYNTHETIC_HISTORICAL_PASS':'SYNTHETIC_CURRENT_PASS','FIXTURE_POLICY_ONLY');
  } catch { return result('REJECT','INVALID_ENVELOPE'); }
}

export function renew(old, context, newKey=1) {
  const oldCheck=verifyEvidence(old,{...context,historical:true});
  if(oldCheck.status!=='SYNTHETIC_HISTORICAL_PASS') throw Error('Old evidence cannot be upgraded');
  const next=issue({kind:'SYNTHETIC_RENEWAL',original_envelope_sha256:digest(old),
    original_algorithm:old.payload.algorithm,previous_validation:oldCheck.status,
    scientific_admission:'PENDING'},context.now,newKey);
  if(verifyEvidence(next,context).status!=='SYNTHETIC_CURRENT_PASS') throw Error('New key not currently valid');
  return next; // Preserve original envelope separately; do not rewrite it.
}

const grantFields=['id','subject','action','resource','dataClass','destination','from','until','budgetCents','policy'];
const proposalFields=['id','subject','action','resource','dataClass','destination','costCents'];
const exact=(o,keys)=>o && Object.getPrototypeOf(o)===Object.prototype &&
  Object.keys(o).length===keys.length && keys.every(k=>Object.hasOwn(o,k));
export function fixtureGrant() { return {id:'SYNTHETIC-grant',subject:'SYNTHETIC-reviewer',action:'inspect_fixture',
  resource:'SYNTHETIC-report',dataClass:'SYNTHETIC',destination:'offline',from:100,until:300,budgetCents:0,policy:POLICY}; }
export function fixtureProposal(id='SYNTHETIC-p1') { return {id,subject:'SYNTHETIC-reviewer',action:'inspect_fixture',
  resource:'SYNTHETIC-report',dataClass:'SYNTHETIC',destination:'offline',costCents:0}; }

export class FixtureGovernance {
  #grant; #ack=false; #seen=new Set(); #allowed=new Map(); #receipts=new Map(); #spent=0; #audit=[];
  constructor(grant, {auditAvailable=true}={}) {
    // Copy caller-owned grant so a later mutation cannot change an existing fixture decision policy.
    this.#grant=structuredClone(grant); this.auditAvailable=auditAvailable;
  }
  get audit() { return structuredClone(this.#audit); }
  get reservedCents() { return this.#spent; }
  #validGrant() {
    const g=this.#grant;
    return exact(g,grantFields) && g.id==='SYNTHETIC-grant' && g.subject==='SYNTHETIC-reviewer' &&
      g.action==='inspect_fixture' && g.resource==='SYNTHETIC-report' && g.dataClass==='SYNTHETIC' &&
      g.destination==='offline' && g.policy===POLICY && integer(g.from) && integer(g.until) &&
      g.from<g.until && integer(g.budgetCents);
  }
  #record(kind,body) {
    if(!this.auditAvailable) return {status:'BLOCK',reason:'AUDIT_UNAVAILABLE',executed:false};
    // Audit records contain only fixed fixture identifiers and digests, never raw invalid inputs.
    this.#audit=append(this.#audit,{id:'SYNTHETIC-audit-'+this.#audit.length,kind,...body});
    return body;
  }
  ack(grantHash) {
    if(!this.auditAvailable) return this.#record('ack',{});
    if(!this.#validGrant() || grantHash!==digest(this.#grant))
      return this.#record('ack',{status:'BLOCK',reason:'GRANT_MISMATCH',executed:false});
    if(this.#ack) return this.#record('ack',{status:'DUPLICATE',reason:'IDEMPOTENT_ACK',executed:false});
    this.#ack=true;
    return this.#record('ack',{status:'ACK',reason:'FIXTURE_ONLY',executed:false});
  }
  decide(p,now) {
    if(!this.auditAvailable) return this.#record('decision',{});
    const g=this.#grant;
    let reason=null;
    if(!this.#validGrant() || !this.#ack) reason='DEFAULT_DENY_NO_VALID_ACK';
    else if(!integer(now)||now<g.from||now>=g.until) reason='GRANT_EXPIRED_OR_NOT_YET_VALID';
    else if(!exact(p,proposalFields)||!/^SYNTHETIC-[a-zA-Z0-9-]+$/.test(p.id)||!integer(p.costCents)) reason='MALFORMED_PROPOSAL';
    else if(['subject','action','resource','dataClass','destination'].some(k=>p[k]!==g[k])) reason='OUT_OF_SCOPE';
    else if(this.#seen.has(p.id)) reason='REPLAY';
    else if(p.costCents>g.budgetCents-this.#spent) reason='BUDGET_EXCEEDED';
    let proposalHash=null;
    if(!reason) {
      proposalHash=digest(p);
      this.#seen.add(p.id); this.#spent+=p.costCents;
      this.#allowed.set(proposalHash,p.id);
    }
    return this.#record('decision',{status:reason?'BLOCK':'SIMULATED_ALLOW',reason:reason??'FIXTURE_POLICY_ONLY',proposalHash,executed:false});
  }
  receipt(id,proposalHash,outcome) {
    if(!this.auditAvailable) return this.#record('receipt',{});
    if(typeof id!=='string'||!/^SYNTHETIC-[a-zA-Z0-9-]+$/.test(id)||
       !this.#allowed.has(proposalHash)||outcome!=='SIMULATED_NO_EXECUTION')
      return this.#record('receipt',{status:'BLOCK',reason:'INVALID_RECEIPT',executed:false});
    const h=digest({proposalHash,outcome});
    // One receipt per allowed proposal, also deduplicate receipt identifiers.
    const previous=this.#receipts.get(id), priorProposal=this.#receipts.get('proposal:'+proposalHash);
    if(previous || priorProposal) return this.#record('receipt',{
      status:previous===h && priorProposal===id?'DUPLICATE':'BLOCK',
      reason:previous===h && priorProposal===id?'IDEMPOTENT_RECEIPT':'RECEIPT_CONFLICT',executed:false});
    this.#receipts.set(id,h);this.#receipts.set('proposal:'+proposalHash,id);
    return this.#record('receipt',{status:'RECORDED',reason:'FIXTURE_ONLY',executed:false});
  }
}

// Proposed overlay on existing passports, NOT a migration of the Bondo schema.
export function assessPassport(p) {
  const fields=['source_url','licence','method_version','input_sha256','output_sha256','permission',
    'retention_until','deletion_policy','review_state','algorithm_profile','scientific_admission'];
  if(!exact(p,fields)) return result('HOLD','MISSING_OR_EXTRA_FIELD');
  if(p.permission!=='SYNTHETIC_ONLY'||p.review_state!=='PENDING'||p.scientific_admission!=='PENDING')
    return result('REJECT','UNAUTHORIZED_PROMOTION_OR_DISCLOSURE');
  if(fields.some(k=>typeof p[k]!=='string'||!p[k]||p[k]==='UNKNOWN')) return result('HOLD','UNKNOWN_FIELD');
  if(!/^https:\/\/example\.invalid\//.test(p.source_url)||p.licence!=='SYNTHETIC-NOT-A-DATA-LICENCE'||
    !/^[a-f0-9]{64}$/.test(p.input_sha256)||!/^[a-f0-9]{64}$/.test(p.output_sha256)||
    p.algorithm_profile!==PROFILE) return result('REJECT','INVALID_FIXTURE_PROFILE');
  return result('SYNTHETIC_FIELDS_PRESENT','NOT_LEGAL_OR_SCIENTIFIC_ADMISSION');
}
