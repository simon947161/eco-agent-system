"""Verify audit package integrity and bounded claims. No source mutations or network."""
import hashlib,json,re,datetime as dt
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
    checks=[]
    def check(name,ok):
        checks.append({'name':name,'pass':bool(ok)})
        if not ok:raise AssertionError(name)
    manifest=json.loads((HERE/'evidence/manifest.json').read_text(encoding='utf8'))
    for row in manifest['files']:
        path=HERE/row['path'];check('sha256 '+row['path'],path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'])
    expected={x['path'] for x in manifest['files']}|{'evidence/manifest.json','evidence/package_checks.json'}
    actual={p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    check('Exact package allowlist',actual-{'evidence/package_checks.json'}==expected-{'evidence/package_checks.json'})
    for p in HERE.glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
            if '://' not in link:check(p.name+' local link '+link,(p.parent/link.split('#')[0]).is_file())
    for name in ['data_checks','contract_checks','snapshot_inventory']:
        obj=json.loads((HERE/f'evidence/{name}.json').read_text(encoding='utf8'));check(name+' PASS',obj['status']=='PASS')
    control=json.loads((HERE/'evidence/control_plane.json').read_text(encoding='utf8'))
    check('Live render not fabricated',control['browser']['live_map_desktop']==control['browser']['live_map_mobile']=='NOT_VERIFIED')
    check('Production restore not claimed',control['rollback']['production_restore_tested'] is False)
    check('Frozen references retained',all(r['draft'] and not r['merged'] for r in control['frozen_refs']))
    payload='\n'.join(p.read_text(encoding='utf8') for p in HERE.rglob('*') if p.is_file() and p.suffix in ['.md','.json','.py','.cjs'])
    # Actual credential patterns; field-name mentions in the audit are not secrets.
    check('No GitHub token material',not re.search(r'gh[pousr]_[A-Za-z0-9]{20,}',payload))
    check('No signed media URL',not re.search(r'https://[^\s"<>]*[?&]sig=',payload))
    out={'status':'PASS','observed_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'check_count':len(checks),'checks':checks,'limits':'Not a general secret detector, scientific validator or live browser test.'}
    (HERE/'evidence/package_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'status':'PASS','checks':len(checks)}))
if __name__=='__main__':main()
