"""Independently reuse the pinned PR217 Python raw-array validator; no data access."""
import argparse,datetime as dt,hashlib,importlib.util,json,re,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pr217',type=Path,required=True);a=p.parse_args();clock=time.perf_counter();cpu=time.process_time();rows=[]
 def check(name,ok):
  rows.append({'name':name,'pass':bool(ok)})
  if not ok:raise AssertionError(name)
 def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
 index=(HERE/'index.html').read_bytes();bundle=json.loads(re.search(r'id="safe-bundle" type="application/json">(.*?)</script>',index.decode('utf8'),re.S)[1]);receipt=json.loads((HERE/'evidence/build.json').read_text(encoding='utf8'))
 for pin in receipt['input_pins']['files']:
  b=(a.pr217/pin['path']).read_bytes();check('Upstream unchanged '+pin['path'],blob(b)==pin['blob'] and hashlib.sha256(b).hexdigest()==receipt['baseline_sha256_before'][pin['path']])
 b=(a.pr217/'build.py').read_bytes();check('Pinned independent validator',blob(b)=='d897dfbdde7c390689438258fed66254adfd6447')
 spec=importlib.util.spec_from_file_location('fixed_prior_validator',a.pr217/'build.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 audits=[]
 for packet in bundle['packets']:
  b=packet['text'].encode('utf8');check(packet['id']+' Git blob and SHA256',blob(b)==packet['blob'] and hashlib.sha256(b).hexdigest()==packet['sha256']);d=json.loads(packet['text']);audit=mod.audit_live(d);check(packet['id']+' 32 independent raw array checks',audit['array_checks']==32);audits.append({'id':packet['id'],'array_checks':audit['array_checks'],'coverage':audit['coverage'],'input_gzip_sha256':audit['input_gzip_sha256']})
 check('Compiled file matches build receipt',hashlib.sha256(index).hexdigest()==receipt['index_sha256'])
 before=json.loads((HERE/'evidence/baseline_reproduction.json').read_text(encoding='utf8'));gaps=[x for x in before['records'] if x['kind']=='gap_reproduction'];check('Nine baseline gaps actually reproduced',len(gaps)==9 and all(x['status']=='PASS' for x in gaps))
 tests=json.loads((HERE/'evidence/safe_tests.json').read_text(encoding='utf8'));check('Three exact-state hash proofs',len(tests['stateProofs'])==3 and all(x['state_before_sha256']==x['state_after_sha256'] for x in tests['stateProofs']))
 out={'status':'PASS','observed_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'checks':len(rows),'records':rows,'raw_array_checks':64,'raw_audits':audits,'elapsed_seconds':time.perf_counter()-clock,'CPU_seconds':time.process_time()-cpu,'scope':'Existing independent raw daily validator, immutable input identity, exact-state hashes. Rolling diagnoses and new science not rerun.'}
 (HERE/'evidence/independent_inputs.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'status':'PASS','checks':len(rows),'raw_arrays':64}))
if __name__=='__main__':main()
