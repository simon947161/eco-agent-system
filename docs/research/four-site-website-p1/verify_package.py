"""Verify delivery evidence and package bytes. --seal explicitly records a new manifest."""
import argparse, datetime as dt, hashlib, json, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
EXCLUDED={'evidence/manifest.json','evidence/package_checks.json'}
def read(name): return json.loads((HERE/name).read_text(encoding='utf8'))
def sha(b): return hashlib.sha256(b).hexdigest()
def entry(path):
    b=path.read_bytes()
    return {'path':path.relative_to(HERE).as_posix(),'bytes':len(b),'sha256':sha(b),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--seal',action='store_true');args=parser.parse_args()
    records=[]
    def check(name,condition):
        records.append({'name':name,'status':'PASS' if condition else 'FAIL'})
        if not condition: raise AssertionError(name)
    receipts={n:read('evidence/'+n+'.json') for n in ['build','safe_tests','adapter_tests','independent_inputs','baseline_reproduction','gap_closure','browser_boundary','resources']}
    for n in ['build','safe_tests','adapter_tests','independent_inputs','baseline_reproduction']:
        r=receipts[n];check(n+' actual PASS receipt',r['status']=='PASS' and all(x.get('status')=='PASS' or x.get('pass') is True for x in r.get('records',[])))
    check('Counts are separate and exact',(receipts['safe_tests']['checks'],receipts['adapter_tests']['checks'],receipts['independent_inputs']['checks'],receipts['baseline_reproduction']['tests'])==(65,15,15,30))
    check('64 independent raw array comparisons',receipts['independent_inputs']['raw_array_checks']==64)
    digest=sha((HERE/'index.html').read_bytes())
    check('Built and executed identical HTML',digest==receipts['build']['index_sha256']==receipts['safe_tests']['source_index_sha256']==receipts['adapter_tests']['index_sha256'])
    check('Upstream before/after hash equality',receipts['build']['upstream_unchanged'] and receipts['build']['baseline_sha256_before']==receipts['build']['baseline_sha256_after'])
    pins=read('input_pins.json');check('Fixed prerequisite heads',pins['pr217']=='a4c360f9b5a2699f7739b8dacc44983df9e07f5b' and pins['pr218']=='2834efeb532b84b2ac6e957eb46fa0731654d0fb')
    baseline={r['name'] for r in receipts['baseline_reproduction']['records'] if r['kind']=='gap_reproduction'}
    safe={r['name'] for r in receipts['safe_tests']['records'] if r['status']=='PASS'}
    gaps=receipts['gap_closure']['gaps'];check('Nine one-to-one baseline gaps',len(gaps)==9 and {g['baseline_test'] for g in gaps}==baseline and {g['id'] for g in gaps}=={'G'+str(i) for i in range(1,10)})
    for gap in gaps:
        check(gap['id']+' actual fix assertion linked',bool(gap['fix_tests']) and all(t in safe for t in gap['fix_tests']) and gap['core_status']=='VERIFIED_NON_BROWSER' and gap['browser_status']=='NOT_VERIFIED')
    check('Browser boundary not reported as pass',receipts['browser_boundary']['status']=='NOT_VERIFIED' and not receipts['browser_boundary']['workaround_attempted'] and receipts['adapter_tests']['scope'].endswith('Desktop/mobile NOT_VERIFIED.'))
    proof=receipts['safe_tests']['stateProofs'];check('Three exact-state proofs',len(proof)==3 and all(p['state_before_sha256']==p['state_after_sha256'] for p in proof))
    r=receipts['resources'];check('Resource bounds at receipt',r['elapsed_minutes_at_receipt']<240 and r['incremental_cost_AUD']==0 and r['new_environmental_requests']==0 and r['automatic_escalations']==0)
    for path in sorted(HERE.glob('*.md')):
        text=path.read_text(encoding='utf8');missing=[]
        for target in re.findall(r'\]\(([^)]+)\)',text):
            if not re.match(r'https?://|#',target) and not (path.parent/target.split('#')[0]).is_file(): missing.append(target)
        check(path.name+' local links resolve',not missing)
    check('README keeps pending gates','BROWSER_ACCEPTANCE_PENDING / STAGING_HOLD / SCIENCE_PENDING' in (HERE/'README.md').read_text(encoding='utf8'))
    files=sorted((p for p in HERE.rglob('*') if p.is_file() and p.relative_to(HERE).as_posix() not in EXCLUDED),key=lambda p:p.relative_to(HERE).as_posix())
    actual=[entry(p) for p in files]
    check('Delivery contains only declared text formats',all(p.suffix in {'.md','.html','.js','.cjs','.py','.json','.diff'} for p in files))
    if args.seal:
        (HERE/'evidence/manifest.json').write_text(json.dumps({'schema':1,'scope':'Package bytes; excludes manifest and package-check receipt to avoid self-reference','excluded':sorted(EXCLUDED),'files':actual},indent=2)+'\n',encoding='utf8')
    manifest=read('evidence/manifest.json');check('Full package manifest exact match',manifest['files']==actual and manifest['excluded']==sorted(EXCLUDED))
    out={'status':'PASS','observed_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'checks':len(records),'records':records,'manifest_sha256':sha((HERE/'evidence/manifest.json').read_bytes()),'sealed_content_files':len(actual),'sealed_content_bytes':sum(x['bytes'] for x in actual),'browser_acceptance':'NOT_VERIFIED','staging':'HOLD'}
    (HERE/'evidence/package_checks.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:v for k,v in out.items() if k!='records'}))
if __name__=='__main__': main()
