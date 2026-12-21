"""Static package/evidence checks. Does not rerun integration or upstream suites."""
import ast,datetime as dt,hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
EXCLUDED={'evidence/package_manifest.json','evidence/package_validation.json'}

def main():
    records=[]
    def check(name,ok):
        records.append({'name':name,'status':'PASS' if ok else 'FAIL'})
        assert ok,name
    files=sorted(p for p in HERE.rglob('*') if p.is_file() and p.relative_to(HERE).as_posix() not in EXCLUDED)
    check('Only bounded research artifact extensions',all(p.suffix in {'.md','.json','.py','.cjs'} for p in files))
    check('No databases or bytecode retained',not any(p.suffix in {'.db','.pyc'} or '__pycache__' in p.parts for p in HERE.rglob('*')))
    for p in files:
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf8'))
        elif p.suffix=='.json':json.loads(p.read_text(encoding='utf8'))
    check('All Python AST and JSON parse',True)
    results=json.loads((HERE/'evidence/integration_results.json').read_text());failed=json.loads((HERE/'evidence/integration_failed_attempt.json').read_text())
    check('Final40 results pass; initial failed run remains distinct',results['status']=='PASS' and results['checks']==40 and all(r['status']=='PASS' for r in results['records']) and failed['status']=='FAIL')
    check('Delivered implementation matches actual tested SHA256',all(hashlib.sha256((HERE/name).read_bytes()).hexdigest()==value for name,value in results['tested_source_sha256'].items()))
    check('No prior-suite or hardware/browser activity',all(results[k]==0 for k in ['existing_suites_rerun','network_requests','gpu_calls','hardware_queries','browser_engine_runs']))
    check('Four actual state hash proofs agree',len(results['state_hash_proofs'])==4 and all(r.get('expected',r.get('before'))==r.get('restored',r.get('after')) for r in results['state_hash_proofs']))
    pins=json.loads((HERE/'baseline_pins.json').read_text());expected={pr+'/'+f['path']:f['git_blob'] for pr,pin in pins.items() for f in pin['files']}
    check('All51 fixed upstream blobs preserved',len(expected)==51 and expected==results['baseline_git_blobs'])
    remote=json.loads((HERE/'evidence/remote_baselines.json').read_text())['refs']
    check('All fixed remote baselines unchanged',len(remote)==14 and all(r['unchanged_from_fixed'] is True for r in remote if r['id']!='data'))
    bad=[];count=0
    for p in files:
        if p.suffix!='.md':continue
        for link in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
            if '://' in link or link.startswith('#'):continue
            count+=1;target=(p.parent/link.split('#')[0]).resolve()
            if not target.is_relative_to(HERE) or (not target.exists() and target.relative_to(HERE).as_posix() not in EXCLUDED):bad.append(link)
    check('Local links resolve inside this package',not bad)
    brief=(HERE/'FOUNDER_BRIEF_ZH.md').read_text(encoding='utf8')
    check('Chinese brief includes boundaries',all(x in brief for x in ['DELL-DORA','GPU01','A$0','40','Staging HOLD','P2-B/C1','PR187']))
    secret_patterns=[r'-----BEGIN [A-Z ]*PRIVATE KEY-----',r'gh[pousr]_[A-Za-z0-9]{30,}',r'sk-[A-Za-z0-9]{40,}']
    check('No obvious credential patterns',not any(re.search(pattern,p.read_text(encoding='utf8')) for p in files for pattern in secret_patterns))
    manifest={'scope':'Package except manifest/validation; complete bytes also verified using remote Git tree','files':[{'path':p.relative_to(HERE).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]}
    raw=(json.dumps(manifest,indent=2)+'\n').encode();(HERE/'evidence/package_manifest.json').write_bytes(raw)
    receipt={'status':'PASS','checked_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'records':records,'files_hashed':len(files),'bytes_hashed':sum(f['bytes'] for f in manifest['files']),'local_links':count,'manifest_sha256':hashlib.sha256(raw).hexdigest(),'scope':'Static package evidence checks, no suite rerun'}
    (HERE/'evidence/package_validation.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
