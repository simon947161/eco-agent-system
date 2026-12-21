// These are offline contract fixtures, not target testing or exploit reproduction.
import assert from 'node:assert/strict';
import {generateKeyPairSync, sign, verify, getFips} from 'node:crypto';
import {issue,verifyEvidence,renew,registry,bytes,sha,checkpoint,verifyLog,FixtureGovernance,
  fixtureGrant,fixtureProposal,assessPassport,PROFILE} from './defensive.mjs';
const results=[];
function check(id, fn) { try {fn(); results.push({id,status:'PASS'});} catch(e) {results.push({id,status:'FAIL',error:e.message});} }
const copy=structuredClone;
const digest=x=>sha(bytes(x));
const evidence=()=>issue({id:'SYNTHETIC-evidence',assertion:'UNVERIFIED'},200);
const anchor=e=>new Map([[digest(e),{domain:'SYNTHETIC_PINNED_WITNESS',at:210}]]);
const current=(e,options={})=>verifyEvidence(e,{now:220,...options});
const historical=(e,options={})=>verifyEvidence(e,{now:400,historical:true,anchors:anchor(e),...options});
const setup=(g=fixtureGrant())=>{const engine=new FixtureGovernance(g);engine.ack(digest(g));return engine;};
const passport=()=>({source_url:'https://example.invalid/SYNTHETIC',licence:'SYNTHETIC-NOT-A-DATA-LICENCE',
 method_version:'SYNTHETIC-v1',input_sha256:'0'.repeat(64),output_sha256:'1'.repeat(64),permission:'SYNTHETIC_ONLY',
 retention_until:'2027-01-01',deletion_policy:'SYNTHETIC-local-delete-keep-tombstone',review_state:'PENDING',
 algorithm_profile:PROFILE,scientific_admission:'PENDING'});

check('C01 current-valid signed profile',()=>assert.equal(current(evidence()).status,'SYNTHETIC_CURRENT_PASS'));
check('C02 changed evidence rejected',()=>{const e=evidence();e.payload.content.assertion='CHANGED';assert.equal(current(e).status,'REJECT');});
check('C03 unknown signed algorithm rejected',()=>{const e=evidence();const p={...e.payload,algorithm:'UNKNOWN'};
 // Re-sign fixture metadata using the borrowed public test-key module.
 return assert.equal(current(rawEnvelope(p)).reason,'UNSUPPORTED_PROFILE_OR_ALGORITHM');});
check('C04 current expired key rejected',()=>assert.equal(current(evidence(),{now:300}).reason,'KEY_OUTSIDE_VALIDITY'));
check('C05 current revoked key rejected',()=>{const keys=registry();keys['public-test-0'].revokedAt=215;assert.equal(current(evidence(),{keys}).reason,'REVOKED');});
check('C06 independently anchored old evidence allowed only in historical fixture mode',()=>assert.equal(historical(evidence()).status,'SYNTHETIC_HISTORICAL_PASS'));
check('C07 self-asserted time without anchor cannot recover expired key',()=>assert.equal(historical(evidence(),{anchors:new Map()}).status,'HOLD'));
check('C08 wrong-envelope anchor not transferable',()=>{const e=evidence(),other=issue({id:'SYNTHETIC-other'},200);assert.equal(historical(e,{anchors:anchor(other)}).status,'HOLD');});
check('C09 pre-anchor compromise invalidates historical evidence',()=>{const keys=registry();keys['public-test-0'].compromiseAt=205;assert.equal(historical(evidence(),{keys}).reason,'COMPROMISED');});
check('C10 post-anchor administrative revocation retains earlier fixture history',()=>{const keys=registry();keys['public-test-0'].revokedAt=250;assert.equal(historical(evidence(),{keys}).status,'SYNTHETIC_HISTORICAL_PASS');});
check('C11 unknown verifier key rejected',()=>assert.equal(current(evidence(),{keys:{}}).reason,'UNTRUSTED_KEY'));
check('C12 future or earlier-than-statement witness rejected',()=>{const e=evidence();for(const at of [190,401]) assert.equal(historical(e,{anchors:new Map([[digest(e),{domain:'SYNTHETIC_PINNED_WITNESS',at}]])}).status,'HOLD');});
check('C13 rotation renewal preserves original bytes, digest, and PENDING',()=>{const e=evidence(),before=bytes(e);const n=renew(e,{now:400,anchors:anchor(e)});
 assert.deepEqual(bytes(e),before);assert.equal(n.key_id,'public-test-1');assert.equal(n.payload.content.original_envelope_sha256,digest(e));assert.equal(n.payload.content.scientific_admission,'PENDING');assert.equal(current(n,{now:400}).status,'SYNTHETIC_CURRENT_PASS');});
check('C14 renewal cannot launder unverifiable history',()=>assert.throws(()=>renew(evidence(),{now:400,anchors:new Map()}),/cannot be upgraded/));
check('C15 renewal cannot use expired replacement key',()=>{const e=evidence();assert.throws(()=>renew(e,{now:400,anchors:anchor(e)},0),/not currently valid/);});
check('C16 invalid/missing key validity policy fails closed',()=>{const keys=registry();delete keys['public-test-0'].revokedAt;assert.equal(current(evidence(),{keys}).reason,'INVALID_KEY_POLICY');});
check('C17 authenticated unsupported physical statement stays unproven',()=>{const r=current(evidence());assert.equal(r.physical_truth,'NOT_ESTABLISHED');assert.equal(r.scientific_admission,'PENDING');});

// Ephemeral synthetic keypair only. No key material is exported or written.
let pqc;
try {pqc=generateKeyPairSync('ml-dsa-65');}
catch {results.push({id:'PQC library availability',status:'BLOCKED',error:'ML-DSA-65 unavailable; no fallback algorithm substitution'});}
if(pqc) {
 check('C18 native ML-DSA-65 genuine sign and verify',()=>{const b=Buffer.from('SYNTHETIC P0');assert.equal(verify(null,b,pqc.publicKey,sign(null,b,pqc.privateKey)),true);});
 check('C19 native ML-DSA-65 changed message rejected',()=>{const s=sign(null,Buffer.from('SYNTHETIC P0'),pqc.privateKey);assert.equal(verify(null,Buffer.from('SYNTHETIC CHANGED'),pqc.publicKey,s),false);});
 check('C20 native ML-DSA-65 unrelated ephemeral key rejected',()=>{const other=generateKeyPairSync('ml-dsa-65'),b=Buffer.from('SYNTHETIC P0');assert.equal(verify(null,b,other.publicKey,sign(null,b,pqc.privateKey)),false);});
}

check('G01 missing trusted grant defaults to BLOCK',()=>assert.equal(new FixtureGovernance(null).decide(fixtureProposal(),200).status,'BLOCK'));
check('G02 missing ACK defaults to BLOCK',()=>assert.equal(new FixtureGovernance(fixtureGrant()).decide(fixtureProposal(),200).reason,'DEFAULT_DENY_NO_VALID_ACK'));
check('G03 ACK must bind exact grant digest',()=>assert.equal(new FixtureGovernance(fixtureGrant()).ack('0'.repeat(64)).status,'BLOCK'));
check('G04 repeated ACK is idempotent',()=>{const g=fixtureGrant(),e=setup(g);assert.equal(e.ack(digest(g)).status,'DUPLICATE');assert.equal(e.reservedCents,0);});
check('G05 valid zero-cost fixture allows no actual execution',()=>{const r=setup().decide(fixtureProposal(),200);assert.equal(r.status,'SIMULATED_ALLOW');assert.equal(r.executed,false);});
check('G06 all five permission dimensions are enforced',()=>{for(const k of ['subject','action','resource','dataClass','destination']) {const p=fixtureProposal();p[k]='SYNTHETIC-unauthorized';assert.equal(setup().decide(p,200).reason,'OUT_OF_SCOPE');}});
check('G07 expiry is exclusive; future grant also blocked',()=>{for(const now of [99,300]) assert.equal(setup().decide(fixtureProposal(),now).reason,'GRANT_EXPIRED_OR_NOT_YET_VALID');});
check('G08 replay cannot reserve twice',()=>{const e=setup(),p=fixtureProposal();e.decide(p,200);assert.equal(e.decide(p,200).reason,'REPLAY');assert.equal(e.reservedCents,0);});
check('G09 zero budget rejects any positive proposed cost',()=>{const p=fixtureProposal();p.costCents=1;assert.equal(setup().decide(p,200).reason,'BUDGET_EXCEEDED');});
check('G10 missing, unknown, negative, fractional or unsafe costs rejected',()=>{for(const v of [undefined,null,'0',-1,0.5,Infinity,Number.MAX_SAFE_INTEGER+1]) {const p=fixtureProposal();if(v===undefined) delete p.costCents;else p.costCents=v;assert.equal(setup().decide(p,200).status,'BLOCK');}});
check('G11 model suggestion cannot introduce an approval field',()=>{const p={...fixtureProposal(),modelSaysAllow:true};assert.equal(setup().decide(p,200).status,'BLOCK');});
check('G12 audit unavailable prevents any allow or reservation',()=>{const g=fixtureGrant(),e=new FixtureGovernance(g,{auditAvailable:false});assert.equal(e.ack(digest(g)).status,'BLOCK');assert.equal(e.decide(fixtureProposal(),200).reason,'AUDIT_UNAVAILABLE');assert.equal(e.reservedCents,0);});
check('G13 receipt must refer to an allowed decision and cannot claim real execution',()=>{const e=setup();assert.equal(e.receipt('SYNTHETIC-r','0'.repeat(64),'SIMULATED_NO_EXECUTION').status,'BLOCK');const d=e.decide(fixtureProposal(),200);assert.equal(e.receipt('SYNTHETIC-r',d.proposalHash,'SUCCESS').status,'BLOCK');});
check('G14 duplicate identical receipt is idempotent; alternate id conflicts',()=>{const e=setup(),d=e.decide(fixtureProposal(),200);assert.equal(e.receipt('SYNTHETIC-r',d.proposalHash,'SIMULATED_NO_EXECUTION').status,'RECORDED');assert.equal(e.receipt('SYNTHETIC-r',d.proposalHash,'SIMULATED_NO_EXECUTION').status,'DUPLICATE');assert.equal(e.receipt('SYNTHETIC-r2',d.proposalHash,'SIMULATED_NO_EXECUTION').status,'BLOCK');});
check('G15 receipt id cannot be reassigned to another decision',()=>{const e=setup(),a=e.decide(fixtureProposal('SYNTHETIC-a'),200),b=e.decide(fixtureProposal('SYNTHETIC-b'),200);e.receipt('SYNTHETIC-r',a.proposalHash,'SIMULATED_NO_EXECUTION');assert.equal(e.receipt('SYNTHETIC-r',b.proposalHash,'SIMULATED_NO_EXECUTION').reason,'RECEIPT_CONFLICT');});
check('G16 actual decisions and rejections use reused PR209 audit chain',()=>{const e=setup();e.decide(fixtureProposal(),200);e.decide(fixtureProposal(),200);const log=e.audit;assert.equal(log.length,3);assert.equal(verifyLog(log,checkpoint(log)).verified,true);log[1].payload.event.status='CHANGED';assert.throws(()=>verifyLog(log,checkpoint(e.audit)));});
check('G17 post-construction caller mutation cannot expand grant',()=>{const g=fixtureGrant(),e=setup(g);g.budgetCents=100;const p=fixtureProposal();p.costCents=1;assert.equal(e.decide(p,200).reason,'BUDGET_EXCEEDED');});
check('G18 cumulative synthetic reservation cannot exceed declared toy budget',()=>{const g=fixtureGrant();g.budgetCents=2;const e=setup(g),p=fixtureProposal();p.costCents=2;assert.equal(e.decide(p,200).status,'SIMULATED_ALLOW');assert.equal(e.reservedCents,2);const p2=fixtureProposal('SYNTHETIC-other');p2.costCents=1;assert.equal(e.decide(p2,200).reason,'BUDGET_EXCEEDED');});
check('E01 complete synthetic passport does not promote scientific maturity',()=>{const r=assessPassport(passport());assert.equal(r.status,'SYNTHETIC_FIELDS_PRESENT');assert.equal(r.scientific_admission,'PENDING');});
check('E02 missing licence or unknown retention pauses reliance',()=>{const p=passport();delete p.licence;assert.equal(assessPassport(p).status,'HOLD');const q=passport();q.retention_until='UNKNOWN';assert.equal(assessPassport(q).status,'HOLD');});
check('E03 private permission or promoted review rejected',()=>{for(const k of ['permission','review_state','scientific_admission']) {const p=passport();p[k]='APPROVED';assert.equal(assessPassport(p).status,'REJECT');}});
check('E04 malformed digest rejected',()=>{const p=passport();p.input_sha256='not-a-digest';assert.equal(assessPassport(p).status,'REJECT');});

// An explicit counterexample: locally consistent evidence is still not independently witnessed.
check('L01 two contradictory authorized statements both verify; neither establishes physical truth',()=>{
 for(const assertion of ['SYNTHETIC-HOT','SYNTHETIC-COLD']) {const r=current(issue({assertion},200));assert.equal(r.status,'SYNTHETIC_CURRENT_PASS');assert.equal(r.physical_truth,'NOT_ESTABLISHED');}
});
const summary=Object.fromEntries(['PASS','FAIL','BLOCKED'].map(s=>[s,results.filter(r=>r.status===s).length]));
console.log(JSON.stringify({schema:'climateos.trust.p0.local_checks.v1',scope:'OFFLINE_SYNTHETIC_ONLY',
 runtime:{node:process.version,openssl:process.versions.openssl,fipsMode:getFips()},summary,results,
 externalCalls:0,keysPersisted:false,scientificAdmission:'PENDING',interoperability:'NOT_TESTED',
 productionSecurity:'NOT_ESTABLISHED'},null,2));
if(summary.FAIL || summary.BLOCKED) process.exitCode=1;

// Static imports are initialized before the checks above execute.
import {envelope as rawEnvelope} from './.cache/evidence.mjs';
