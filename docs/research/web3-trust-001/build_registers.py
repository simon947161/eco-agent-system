"""Generate research crosswalks, never a registry adapter or carbon calculator."""
from pathlib import Path
import csv,hashlib,json
H=Path(__file__).resolve().parent
def table(name,rows):
 with (H/name).open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
sources=[
 ('VC','https://www.w3.org/TR/2025/REC-vc-data-model-2.0-20250515/','2.0','2025-05-15','2025-05-15','Recommendation','Issuer-holder-verifier data model; not a physical-truth oracle','BBS and lifecycle APIs have independent maturity','W3C permissive document licence; links/paraphrase','Published specification and implementation-report link; production adoption not audited','PILOT'),
 ('VC-WEEK','https://www.w3.org/groups/wg/vc/activity/','dynamic activity','2026-12-02','2026-12-01/02','Working Draft activity','Recognized Entities and Data Integrity1.1 drafts published; BBS issues active','Issue activity does not make extensions Recommendations; dynamic page not frozen normative text','Public metadata; no bulk republication','WG activity only','WATCH'),
 ('SCITT','https://www.rfc-editor.org/info/rfc9943/','RFC9943','2026-06','2026-06','Proposed Standard','Signed statement transparency architecture','Draft22 is historical; no ClimateOS service or conformance run','IETF Trust BCP78; paraphrase only','Normative architecture; implementation adoption unverified','PILOT'),
 ('RECEIPTS','https://www.rfc-editor.org/info/rfc9942/','RFC9942','2026-06','2026-06','Proposed Standard','COSE VDS receipts including Merkle proof encodings','Hash-chain checkpoint demo is not a COSE/Merkle receipt','IETF Trust BCP78','Specification verified; interoperability not tested','PILOT'),
 ('SDJWT','https://datatracker.ietf.org/doc/rfc9901/','RFC9901','2025-11','2025-11','Proposed Standard','Selective disclosure of signed JSON claims','Not arbitrary ZKP computation or automatic unlinkability; SD-JWT VC profile separate','IETF Trust BCP78','No wallet exchange or conformance run here','PILOT'),
 ('BBS','https://www.w3.org/TR/2026/CRD-vc-di-bbs-20260910/','1.0 CRD','2026-09-10','2026-09-10','Candidate Recommendation Draft','Selective disclosure and unlinkable derived proofs in cryptosuite','Draft and proof privacy do not remove disclosed-attribute correlation; no BBS run','W3C permissive document licence','Implementation report linked; no local conformance claim','WATCH'),
 ('CBADES','https://www.etsi.org/deliver/etsi_ts/119100_119199/11915201/01.01.01_60/ts_11915201v010101p.pdf','TS119152-1 V1.1.1','2026-03','2026-03','Technical Specification','CB-AdES baseline signatures use CBOR/COSE','Not TS119182-1 (JAdES); not a transparency ledger or automatic legal qualification','ETSI copyright; public read; PDF not redistributed','Published TS verified; no ETSI validation performed','WATCH'),
 ('ETSI-WEEK','https://portal.etsi.org/webapp/WorkProgram/TUBEReport.asp?SearchPage=TRUE&butExpertSearch=Search&includeNonActiveTB=FALSE&includeSubProjectCode=FALSE&optDisplay=ALL&qCLUSTER_BOOLEAN=OR&qEND_CURRENT_STATUS_CODE=11+WI%3BM58&qETSI_ALL=&qFREQUENCIES_BOOLEAN=OR&qINCLUDE_MOVED_ON=&qINCLUDE_SUB_TB=True&qKEYWORD_BOOLEAN=OR&qREPORT_TYPE=SUMMARY&qSORT=REFNB&qSTOPPING_OUTDATED=&qSTOP_FLG=N&qTB_ID=607%3BESI&titleType=all','ESI work programme','2026-12-02','2026-11-29/2026-12-01','Work item status','EN319152-1 transition records stable/final draft steps','Planned2027 approval not current published EN; other2026-12-02 conformance-checker items early draft','Public work item metadata; paraphrase','Schedule only; no release inference','WATCH'),
 ('CDOP','https://www.cdop.info/','2.0','2026-09 launch (homepage)','2026-09','Published industry schema','Homepage announces11 categories; repo supported schema effective26May2026','Technical support date differs from launch; not law or title','Public page; upstream schemas MIT','Supporters count is not independently audited operational adoption','PILOT'),
 ('CDOP-REPO','https://github.com/Carbon-Data-Open-Protocol/Carbon-Data-Open-Protocol/tree/v2.0.0','v2.0.0','not established from tag metadata','supported effective2026-05-26 perREADME','Pinned schema tag','Three MIT schemas acquired viaGitHub; exact paths and field identifiers retained','VERSION path404 at tag; mutablemain may contain unreleased changes; no full schema conformance tested','MIT; LICENSE retained','Pinned source fields audited locally','ADOPT'),
 ('CAD','https://climateactiondata.org/cad-trust-launches-data-model-version-2-0/','2.0 launch','2025-10-23','2025-10-23','Published data model','Metadata harmonization; methodology/location/unit/Article6 evolution','Registry migration and publisher adoption statements not independent full production audit','Public press release; paraphrase','Operational platform described by publisher; no endpoint exercised','PILOT'),
 ('CAD-DICT','https://climateactiondata.org/wp-content/uploads/2026/01/CAD-Trust-Data-Dictionary-v2.0.2-27Jan.xlsx','2.0.2','2026-01-27 filename; exact release date unverified','not established','Published workbook','Actual1160335-byte ZIP/XLSX acquired;246 selected field definitions indexed','Not a registry dataset; title and data rights separate; detailed schema constraints not implemented','Public download; full workbook not redistributed; field identifiers only','Local read-only field verification; no CAD service integration','ADOPT'),
 ('CER','https://cer.gov.au/schemes/australian-carbon-credit-unit-scheme/australian-carbon-credit-units','current public guidance','not stated in reviewed excerpt','not a new weekly event','Authoritative regulator guidance','ACCU title follows registered holder entry; ACCUs held inANREU accounts','Token or facility evidence alone does not establish legal title/issuance/retirement','CER public read; no account or registry writes','Regulated registry described; no personal account access','ADOPT'),
 ('UNFCCC','https://unfccc.int/process-and-meetings/bodies/constituted-bodies/article-64-supervisory-body/rules-and-regulations','A6.4-PROC-REGS-001 v03.0','2026-07-30','2026-07-30','Registry procedure','Article6.4 has separate registry and account procedures','Project/credit authorization and corresponding adjustments cannot be inferred from token ownership','UNFCCC public rules; no document redistribution','Rule index verified; no registry operations performed','ADOPT'),
 ('RATS','https://www.rfc-editor.org/info/rfc9334/','RFC9334','2023-01','2023-01','Informational RFC','Attester/verifier/relying-party architecture','Device posture is not sensor truth or engineering approval','IETF Trust BCP78','Architecture only in this repo','WATCH'),
 ('EAT','https://www.rfc-editor.org/info/rfc9711/','RFC9711','2025-04','2025-04','Proposed Standard','Attestation-oriented claims inCWT/JWT with profiles','Trust policy and manufacturer roots still needed; no hardware attestation here','IETF Trust BCP78','Specification verified; no TEE or device exercised','WATCH'),
 ('CORIM','https://datatracker.ietf.org/doc/draft-ietf-rats-corim/','draft-ietf-rats-corim-12','2026-11-01','2026-11-01','Active Internet-Draft','Reference integrity manifests; intended ProposedStandard','No RFC number assigned on reviewed tracker; not final standard','IETF Trust BCP78','Draft only; no CoRIM parser tested','WATCH'),
 ('ISOZKP','https://www.iso.org/standard/80398.html','ISO/IEC27565:2026 ed1','2026-02','2026-02','Published International Standard','Privacy-preservation ZKP guidelines','Public abstract only; paid37-page full text not purchased; no compliance or algorithm validation','ISOcopyright; public catalogue abstract only','Publication metadata not production ZKP adoption','WATCH'),
 ('AAUTH','https://openid.net/announcing-the-agent-auth-aauth-working-group/','new WG','2026-11-24','first meeting announced2026-11-30','WG launch','Agent identity/principal/authorization charter','Announcement predates target week; scheduled meeting is not verified minutes or final protocol','OpenID public announcement; no copied implementation','No finalized AAuth adoption verified','WATCH'),
 ('AAUTH-WEEK','https://openid.net/wg/aauth/','WG agenda','not stated','2026-11-30 proposed agenda','Agenda only','First meeting agenda posted for30Nov','No confirmed decisions/minutes acquired; do not infer adopted spec','Public agenda metadata','No interoperable implementation tested','WATCH'),
 ('ETH8037','https://eips.ethereum.org/EIPS/eip-8037','EIP8037 Last Call','created2025-10-01','deadline2026-11-01','Last Call at retrieval','State creation gas-cost proposal','Expired deadline does not imply Final or mainnet deployment','EIP CC0; paraphrase','No chain tested; current status captured as read','WATCH'),
 ('ETH8038','https://eips.ethereum.org/EIPS/eip-8038','EIP8038 Last Call','created2025-10-03','deadline2026-11-01','Last Call at retrieval','State-access gas repricing','Not a privacy or carbon evidence standard; no Final/deployment inference','EIP CC0; paraphrase','No execution-client or mainnet test','WATCH'),
 ('ETHFORK','https://blog.ethereum.org/2026/11/06/glamsterdam-8037-8038','EF update inclNov9','2026-11-06','2026-11-06/09','Testnet/delay announcement','Glamsterdam tests exposed contract invariants; Hoodi fork process delayed','Older than weeklywindow; no verified later mainnet activation date found in bounded sources','Public EF article body read; root URL had tool access error','No official weekly activation proof; leave unknown','WATCH'),
 ('ETHGOV','https://eips.ethereum.org/EIPS/eip-1','Living EIP','created2015-10-27','not weekly news','Living process','Draft/Review/LastCall/Final and client coordination differ','Governance process not equivalent to token vote or automatic implementation','EIP CC0','Process documentary evidence only','WATCH'),
 ('REKOR','https://docs.sigstore.dev/logging/verify-release/','v1.6.0+ documentation','not stated','not weekly news','Implementation documentation','Rekor releases provide signatures/provenance and transparency verification routes','Rekor bundle format not identical toSCITT; no binary installed/service call','Public documentation; no source copied','Concrete available tooling, not independent adoption-volume audit','PILOT'),
 ('ED25519','https://www.rfc-editor.org/rfc/rfc8032.html','RFC8032 sec7.1','2017-01','2017-01','Informational RFC','Public Ed25519 test vectors used viaNode builtincrypto','No hand-written cryptographic primitive; public vectors must never secure production','IETF Trust BCP78; public vectors only','One known-answer signature tested locally; not FIPS certification','ADOPT'),
 ('NODE','https://nodejs.org/api/crypto.html','dynamic docs showedv26.14.0','not stated','not weekly news','Implementation API docs','Builtin sign/verify APIs available','Local runtimev24.18.0 differs from live docs; executed tests control local claim','Public documentation; Node runtime already installed','Local Node24 Ed25519 tests; Python cryptography unavailable','ADOPT'),
]
rows=[]
for x in sources:
 k,u,v,p,e,s,c,n,l,i,d=x
 rows.append(dict(id=k,url=u,version=v,publication_date=p,event_date=e,normative_status=s,claim=c,counterevidence=n,licence_access=l,retrieved_utc_date='2026-12-03',retrieved_utc_time='NOT_CAPTURED_PER_SOURCE',maturity_evidence=i,recommendation=d))
table('EVIDENCE_REGISTER.csv',rows)
table('MATURITY_MATRIX.csv',[{k:r[k] for k in ['id','version','normative_status','maturity_evidence','recommendation','counterevidence']} for r in rows])
schema=json.loads((H/'inputs/carbonos-entity-schema.json').read_text())
cad=json.loads((H/'inputs/cad-field-index.json').read_text())['fields'];cadnames={r['api_field'] for r in cad}
cdop=[]
def walk(x):
 if isinstance(x,dict):
  if 'x-cdop-field-path' in x:cdop.append(x['x-cdop-field-path'])
  for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
for p in (H/'upstream').rglob('*.json'):walk(json.loads(p.read_text()))
target={
 'candidate_id':('','', 'LOCAL_ONLY; never registry id'),
 'physical_site_name':('','projectName','CONDITIONAL; facility name not necessarily credited project name'),
 'source_url':('','projectLink','CONDITIONAL; source URL is not necessarily registry project link'),
 'reported_status':('','projectStatus','REJECT_DIRECT; facility operational state differs from carbon project state'),
 'approval_holder':('project_stakeholder.organization[].organization_legal_name','','CONDITIONAL; permission holder not credit owner'),
 'operator_name':('project_stakeholder.organization[].organization_legal_name','','CONDITIONAL; preserve operator role separately'),
 'latitude':('','locationGis','CONDITIONAL; no raw point without CRS/precision/licence review'),
 'longitude':('','locationGis','CONDITIONAL; join to geometry not independent project identity'),
 'crs':('','','EXTENSION_REQUIRED; preserve CRS provenance'),
 'instrument_id':('','','LOCAL_ONLY; environmental instrument id not registry id'),
 'site_id_official':('','','NO_DIRECT_MAPPING; facility id != registry projectId'),
 'science_admission':('','','LOCAL_GATE; never issued credit status'),
}
mapping=[]
for f in schema['required_fields']:
 a,b,c=target.get(f,('','','UNMAPPED; preserve in provenance/evidence extension'))
 assert not a or a in cdop,(f,a)
 assert not b or b in cadnames,(f,b)
 mapping.append(dict(carbonos_field=f,source='PR132/batch-b2/ENTITY_SCHEMA.json@2ec66ae',source_semantics='facility_candidate_not_confirmed_asset',cdop_v2_path=a,cad_v2_api_field=b,decision=c,provenance='source URL/row/time/licence retained; source absent stays null',permission='public/synthetic only; privacy review before any publication',legal_status='NO_ASSET_TITLE_OR_ISSUANCE_ESTABLISHED',double_counting_risk='Do not merge by operator/name; registry-scoped project + issuance/serial + status + time needed'))
for f,a,b,reason in [
 ('MISSING:registry_project_id','project.current_registry_project_id','projectId','Authoritative registry provenance required; do not populate fromcandidate_id'),
 ('MISSING:unit_serial','unit.reference[].serial_number','unitSerialId','Serial namespace and issuance required; token ID is not serial'),
 ('MISSING:issued_quantity','unit.credit_block[].quantity','unitCount','Cannot convert throughput/gas estimate into issued credits'),
 ('MISSING:retirement_beneficiary','unit.retirement[].retirement_beneficiary','unitRetirementBeneficiary','Only authoritative retirement evidence; private beneficiary risk'),
 ('MISSING:unit_status','unit.status[].status','unitStatus','Time/version/history and registry state needed'),
 ('MISSING:owner_account','unit.owner_account_id','','Private; no public ledger export'),
 ('MISSING:authorization_and_corresponding_adjustment','','','Article6 authorization/adjustment proof not in facility schema; UNFCCC procedure governs'),
 ('MISSING:legal_title_document','project.carbon_credit_ownership_documentation','','Documentation pointer != legal adjudication'),
]:
 assert not a or a in cdop;assert not b or b in cadnames
 mapping.append(dict(carbonos_field=f,source='GAP not currentfield',source_semantics='MISSING',cdop_v2_path=a,cad_v2_api_field=b,decision='NOT_POPULATED: '+reason,provenance='Authoritative registry evidence absent',permission='No account/credentials/writes authorized',legal_status='UNKNOWN',double_counting_risk='Cross-registry duplicates/split/retired blocks require reconciliation, not name matching'))
table('CARBONOS_FIELD_MAPPING.csv',mapping)
assert len(mapping)==len(schema['required_fields'])+8
(H/'results').mkdir(exist_ok=True)
(H/'results/mapping-check.json').write_text(json.dumps({'source_fields':len(schema['required_fields']),'mapping_rows':len(mapping),'gap_rows':8,'cdop_verified_paths':len(set(cdop)),'cad_index_fields':len(cad),'all_nonempty_targets_exist':True,'full_schema_validation':'NOT_RUN; selected-path checks only','registry_writes':0},indent=2)+'\n',encoding='utf-8',newline='\n')
print('Evidence entries',len(rows),'mapping rows',len(mapping),'all targets checked')
