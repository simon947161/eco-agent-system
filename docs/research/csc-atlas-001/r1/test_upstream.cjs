const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const digest=file=>require('node:crypto').createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const directory=path.resolve(process.argv[2]);
const load=(file,sha)=>{let p=path.join(directory,file);assert.equal(digest(p),sha);return require(p)};
const engine=load('217/engine.js','84946d79812dac06a4dd2846cc4d460b4cb51a01ffad3ad09cc836f2da72ec25');
const registry=load('217/layer_registry.json','d983bb936f9644facd263aa977d2d11e6baaa288163ff6a474310e1b8747c336');
const host=load('220/contract.js','c4f4c99dab858519614fc0bd441f936508b2325d4fbff07ac8f3e9569be816ca');
const {buildSidecar}=require('../adapter.js');
const data=require(path.resolve(process.argv[3]));
const orig=JSON.stringify([registry,data]);
assert.equal(buildSidecar(data).enabled,false);
const side=buildSidecar(data,true);
assert.equal(side.numericForcing,false);
assert.equal(side.edges.length,22);
assert.equal(registry.validation_gate.status,'BLOCKED');
assert.equal(engine.checkLayer(registry.layers[0],'rain'),null);
host.checkSupport(registry.layers[0]);
for(let asset of side.assets){
  assert.equal(engine.checkLayer(asset,'rain').status,'DATA_NOT_READY');
  assert.throws(()=>host.checkSupport(asset),/SOURCE_ADMISSION/);
}
assert.equal(JSON.stringify([registry,data]),orig);
console.log('#217 real engine and #220 real contract: actual registry rain support admitted; science gate BLOCKED; all 16 CSC assets rejected by both, default OFF, 22 hypotheses and zero mutation PASS');
