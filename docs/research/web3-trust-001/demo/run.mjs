import {writeFileSync,readFileSync,mkdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,resolve} from 'node:path';
import {append,checkpoint,verifyLog,sha,bytes,pedagogicalEnergy} from './evidence.mjs';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..');mkdirSync(resolve(root,'results'),{recursive:true});
// New pedagogical single-state example, not a HEAT solver or a customer estimate.
const inputs={cooling_kW:100,cop:3,recovery_fraction_percent:60,hours:1};
const {compressor:work,rejected:reject,recovered}=pedagogicalEnergy(inputs.cooling_kW,inputs.cop,inputs.recovery_fraction_percent/100,inputs.hours);
const heat=JSON.parse(readFileSync(resolve(root,'inputs/heat-p1-passport.json'),'utf8'));
const event={id:'SYNTHETIC-GEGG-001',evidence_class:'SYNTHETIC',inputs,result:{compressor_kWh:work.toFixed(9),rejected_kWh:reject.toFixed(9),recoverable_kWh:recovered.toFixed(9),unrecovered_kWh:(reject-recovered).toFixed(9)},assumptions:['steady-state','fixed COP','one hour','no pump or pipe losses','no displaced-energy or emissions claim'],uncertainty:'NOT_QUANTIFIED; fixed inputs only',upstream_model:heat.version,upstream_computation_performed:false,signer:'PUBLIC TEST KEY; no professional identity',review:'PENDING'};
const log=append([],event),anchor=checkpoint(log),verification=verifyLog(log,anchor);
const artefact={event,log,anchor,verification,serialization:'ASCII/safe-integer subset; decimal results stored as strings; not JCS',runtime:process.version};
writeFileSync(resolve(root,'results/synthetic-evidence.json'),JSON.stringify(artefact,null,2)+'\n');
writeFileSync(resolve(root,'results/demo-receipt.json'),JSON.stringify({sha256_canonical_event:sha(bytes(event)),energy_balance_residual_kWh:reject-work-inputs.cooling_kW,outputs:verification,blockchain_transactions:0,network_calls:0},null,2)+'\n');
console.log(JSON.stringify({status:'SYNTHETIC_VERIFIED',...event.result,...verification}));
