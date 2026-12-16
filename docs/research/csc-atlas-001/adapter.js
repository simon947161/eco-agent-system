/* CSC-ATLAS-001: read-only metadata sidecar; never mutate the numerical registry. */
(function(root){"use strict";
function buildSidecar(data, enabled=false){
 if(enabled!==true)return Object.freeze({enabled:false,assets:[],nodes:[],edges:[],numericForcing:false});
 if(!data||data.nodes.length!==16||!Array.isArray(data.edges)||!Array.isArray(data.sources))throw Error("CSC schema");
 const ids=new Set(data.nodes.map(n=>n.id));if(ids.size!==16||data.edges.some(e=>!ids.has(e.a)||!ids.has(e.b)||e.status!=="HYPOTHESIS"))throw Error("CSC edge boundary");
 const ids2=new Set(data.sources.map(s=>s.id));if(data.nodes.some(n=>!ids2.has(n.evidence_id)))throw Error("CSC provenance");
 const assets=data.sources.map(s=>({id:s.id,title:s.region+" / Climate Scorecard",themes:["policy","climate","ai"],source_type:"metadata-only",availability:"metadata-only",canonical_ref:data.base_sha,url:s.url,provenance:{archive:s.archive,access:s.read_status,canonical_ref_semantics:"repository compatibility baseline, not a pin of external page"},licence:{status:"restricted",basis:"All Rights Reserved; link and original notes only"},units:null,depth_support:"not a physical field",valid_time:s.date,available_time:s.retrieved_utc,freshness:"REPORT_SNAPSHOT",qc:"partial source review; external bytes not hashed",uncertainty:"unknown",lineage:[s.archive],exploration_eligible:false,validation_eligible:false,admission:"KNOWLEDGE_ONLY_PENDING_REVIEW",limitations:["not observation, model forcing, or validated cooperation"]}));
 return Object.freeze({enabled:true,assets,nodes:data.nodes.slice(),edges:data.edges.slice(),numericForcing:false});
}
if(typeof module!=="undefined")module.exports={buildSidecar};else root.CSCAtlasSidecar={buildSidecar};
})(typeof globalThis!=="undefined"?globalThis:this);
