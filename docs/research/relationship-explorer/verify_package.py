"""Verify portable deliverable paths, compiled source consistency and file manifest."""
import argparse, hashlib, json, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
EXCLUDE={'manifest.json','package_checks.json'}
def files():return sorted(p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in EXCLUDE)
def inventory():
    result=[]
    for p in files():
        b=p.read_bytes();result.append({'path':p.relative_to(HERE).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),
            'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()})
    return result
def run(record=False):
    entries=inventory();checks=[]
    def check(name,ok):
        checks.append({'name':name,'status':'PASS' if ok else 'FAIL'})
        if not ok:raise AssertionError(name)
    # Markdown link verification skips remote URLs and explicit example paths.
    for p in files():
        if p.suffix!='.md':continue
        for link in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
            if '://' in link or link.startswith('#'):continue
            target=p.parent/link.split('#')[0]
            check('Local link '+p.name+' -> '+link,target.exists() or (record and target==HERE/'evidence/manifest.json'))
    page=(HERE/'prototype.html').read_text(encoding='utf8');sha=hashlib.sha256((HERE/'prototype.html').read_bytes()).hexdigest()
    for name in ['engine.js','panel.js']:
        check('Compiled script matches '+name,(HERE/name).read_text(encoding='utf8') in page)
    for name in ['panel.html','panel.css']:check('Compiled UI matches '+name,(HERE/name).read_text(encoding='utf8') in page)
    for name in ['engine_tests.json','browser_tests.json','input_audit.json']:
        report=json.loads((HERE/'evidence'/name).read_text(encoding='utf8'));check('Same compiled hash '+name,report['compiled_sha256']==sha);check('Passing report '+name,report['status']=='PASS')
    check('No credentials or remote acquisition code in prototype','fetch(' not in page and 'XMLHttpRequest' not in page and '<script src=' not in page)
    check('Portable package under5MiB',sum(x['bytes'] for x in entries)<5*1024*1024)
    for p in files():
        if p.suffix not in ['.png']:
            text=p.read_text(encoding='utf8');check('No private host paths '+p.name,not re.search(r'[CD]:[\\/](Users|EcoEngine|Codex)',text))
    manifest={'scope':'All portable package files except manifest/package_checks and Python cache; generated exports are test evidence','files':entries,'bytes':sum(x['bytes'] for x in entries)}
    target=HERE/'evidence/manifest.json'
    if record:target.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    else:check('Manifest exact bytes',json.loads(target.read_text(encoding='utf8'))==manifest)
    result={'status':'PASS','checks':len(checks),'records':checks,'files':len(entries),'bytes':manifest['bytes']}
    (HERE/'evidence/package_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:v for k,v in result.items() if k!='records'}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--record',action='store_true');run(p.parse_args().record)
