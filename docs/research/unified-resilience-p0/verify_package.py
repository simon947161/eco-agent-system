"""Verify this bounded evidence package; does not run old suites or query hardware."""
import ast,datetime as dt,hashlib,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SELF_OUTPUTS={'evidence/package_manifest.json','evidence/package_validation.json'}

def main():
    records=[]
    def check(label,condition):
        records.append({'check':label,'status':'PASS' if condition else 'FAIL'})
        if not condition:raise AssertionError(label)
    files=sorted(p for p in HERE.rglob('*') if p.is_file() and p.relative_to(HERE).as_posix() not in SELF_OUTPUTS)
    check('Only research artifact extensions',all(p.suffix in {'.md','.py','.ps1','.json','.csv'} for p in files))
    check('No transient databases or caches',not any(p.suffix in {'.db','.pyc'} or '__pycache__' in p.parts for p in HERE.rglob('*')))
    for p in files:
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf8'),filename=p.name)
        if p.suffix=='.json':json.loads(p.read_text(encoding='utf8'))
    check('Python AST and JSON parse',True)
    unresolved=[];link_count=0
    for p in files:
        if p.suffix!='.md':continue
        for link in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
            if '://' in link or link.startswith('#'):continue
            link_count+=1
            target=(p.parent/link.split('#')[0]).resolve()
            if not target.is_relative_to(HERE) or (not target.exists() and target.relative_to(HERE).as_posix() not in SELF_OUTPUTS):unresolved.append(link)
    check('Local document links resolve inside package',not unresolved)
    h=json.loads((HERE/'evidence/host_boundary.json').read_text())
    check('Wrong host refused without hardware query',h['status']=='HOST_ACCESS_BLOCKED' and h['guard_process_exit_code']==3 and h['guard_result']['hardware_queries_executed']==0 and h['powershell_syntax_errors']==0)
    r=json.loads((HERE/'evidence/recovery_simulation.json').read_text())
    check('New model receipt all PASS and actual hash equality',r['status']=='PASS' and r['checks']==16 and all(x['status']=='PASS' for x in r['records']) and r['proofs'][0]['before_sha256']==r['proofs'][0]['after_sha256'])
    check('Old suite and hardware counts remain zero',r['existing_suites_rerun']==0 and r['host_hardware_tests']==0 and r['network_requests']==0 and r['GPU_calls']==0)
    b=json.loads((HERE/'evidence/baseline_integrity.json').read_text())
    check('13 fixed refs and 29 PR220 artifact hashes preserved',len(b['pins'])==13 and all(x['unchanged'] for x in b['pins']) and b['pr220_artifact_files_verified']==29 and all(x['unchanged'] for x in b['artifacts']))
    sys.dont_write_bytecode=True
    from compute_costs import calculate
    a=json.loads((HERE/'cost_assumptions.json').read_text());c=json.loads((HERE/'evidence/cost_results.json').read_text())
    check('Cost output reproducible from declared assumptions',all(c[k]==v for k,v in calculate(a).items()) and c['validation']['status']=='PASS')
    brief=(HERE/'FOUNDER_BRIEF_ZH.md').read_text(encoding='utf8')
    check('Brief preserves material blockers',all(s in brief for s in ['HOST_ACCESS_BLOCKED','NOT_VERIFIED','HOLD','A$0','16','P2-B/C1']))
    # Obvious secret patterns only; does not substitute for human content review.
    patterns=[r'-----BEGIN [A-Z ]*PRIVATE KEY-----',r'gh[pousr]_[A-Za-z0-9]{30,}',r'sk-[A-Za-z0-9]{40,}']
    check('No obvious credential patterns',not any(re.search(pattern,p.read_text(encoding='utf8')) for p in files for pattern in patterns))
    manifest={'scope':'All package inputs except manifest and validation receipt; those are protected by remote Git blob verification','files':[{'path':p.relative_to(HERE).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]}
    raw=(json.dumps(manifest,indent=2)+'\n').encode();(HERE/'evidence/package_manifest.json').write_bytes(raw)
    result={'status':'PASS','verified_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'scope':'package and evidence consistency only','records':records,'local_links_checked':link_count,'files_hashed':len(files),'bytes_hashed':sum(x['bytes'] for x in manifest['files']),'manifest_sha256':hashlib.sha256(raw).hexdigest()}
    (HERE/'evidence/package_validation.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
