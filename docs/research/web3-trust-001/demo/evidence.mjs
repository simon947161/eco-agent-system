// OFFLINE SYNTHETIC RESEARCH ONLY. Public RFC8032 test-vector seeds, never real keys.
import {createHash,createPrivateKey,createPublicKey,sign,verify} from 'node:crypto';
export const sha = b => createHash('sha256').update(b).digest('hex');
// Deliberately narrow JSON subset, NOT RFC8785/JCS: sorted ASCII keys, strings,
// booleans, null and safe integers only. Duplicate JSON keys rejected by callers
// are NOT supported: APIs accept objects, not arbitrary raw JSON text.
export function canonical(x) {
  if (x===null || typeof x==='boolean') return JSON.stringify(x);
  if (typeof x==='string') { if(!/^[\x20-\x7e]*$/.test(x)) throw Error('ASCII only'); return JSON.stringify(x); }
  if (typeof x==='number' && Number.isSafeInteger(x) && !Object.is(x,-0)) return String(x);
  if (Array.isArray(x)) return '['+x.map(canonical).join(',')+']';
  if (typeof x==='object' && x && Object.getPrototypeOf(x)===Object.prototype) {
    return '{'+Object.keys(x).sort().map(k=>canonical(k)+':'+canonical(x[k])).join(',')+'}';
  }
  throw Error('Unsupported JSON value');
}
export const bytes = x => Buffer.from(canonical(x),'utf8');
const seeds=[
 '9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60',
 '4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb'];
export const keys=seeds.map(seed=>{
 const privateKey=createPrivateKey({key:Buffer.from('302e020100300506032b657004220420'+seed,'hex'),format:'der',type:'pkcs8'});
 return {privateKey,publicKey:createPublicKey(privateKey)};
});
export function envelope(payload,keyIndex=0) {
 return {payload,key_id:'public-test-'+keyIndex,signature:sign(null,bytes(payload),keys[keyIndex].privateKey).toString('hex')};
}
export function verifyEnvelope(e,revoked=new Set()) {
 if (!e || !/^public-test-[01]$/.test(e.key_id) || revoked.has(e.key_id)) throw Error('Key unavailable/revoked');
 if(!/^[a-f0-9]{128}$/.test(e.signature)) throw Error('Signature encoding');
 if(!verify(null,bytes(e.payload),keys[Number(e.key_id.slice(-1))].publicKey,Buffer.from(e.signature,'hex'))) throw Error('Signature invalid');
 return e.payload;
}
export function append(log,event,keyIndex=0) {
 if(log.some(x=>x.payload.event.id===event.id)) throw Error('Replay');
 const p={domain:'climateos.web3-trust.synthetic.v1',sequence:log.length+1,previous:log.length?sha(bytes(log.at(-1))):'GENESIS',event};
 return [...log,envelope(p,keyIndex)];
}
export function checkpoint(log) { return envelope({domain:'climateos.synthetic.checkpoint.v1',size:log.length,head:log.length?sha(bytes(log.at(-1))):'GENESIS'},1); }
export function verifyLog(log,anchor,revoked=new Set()) {
 if(!Array.isArray(log)||log.length>100) throw Error('Size limit');
 const c=verifyEnvelope(anchor); // separately pinned public witness key; mock, not independent service
 if(c.domain!=='climateos.synthetic.checkpoint.v1'||anchor.key_id!=='public-test-1'||c.size!==log.length) throw Error('Checkpoint mismatch');
 let prev='GENESIS';const ids=new Set();
 for(let i=0;i<log.length;i++) {
  const p=verifyEnvelope(log[i],revoked);
  if(p.domain!=='climateos.web3-trust.synthetic.v1'||p.sequence!==i+1||p.previous!==prev) throw Error('Chain mismatch');
  if(typeof p.event?.id!=='string'||ids.has(p.event.id)) throw Error('Replay/invalid id');
  ids.add(p.event.id);prev=sha(bytes(log[i]));
 }
 if(c.head!==prev) throw Error('Head mismatch');
 return {verified:true,events:log.length,physical_truth:'NOT_ESTABLISHED'};
}
export function assertSyntheticCarbonRecord(r) {
 if(r.science_admission!=='PENDING'||r.registry_project_id!==null||r.issued_units!==null||r.is_credit!==false) throw Error('Unauthorized asset promotion');
 if(!r.candidate_id?.startsWith('SYNTHETIC-')) throw Error('Synthetic only');
 return true;
}
export function pedagogicalEnergy(cooling,cop,fraction,hours=1) {
 if(![cooling,cop,fraction,hours].every(Number.isFinite)||cooling<0||cop<=0||fraction<0||fraction>1||hours<0) throw Error('Invalid physical input');
 const compressor=cooling/cop*hours,rejected=cooling*hours+compressor;
 return {compressor,rejected,recovered:rejected*fraction,remainder:rejected*(1-fraction)};
}
