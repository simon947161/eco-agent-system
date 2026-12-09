"""Package integrity, provenance and internal-link verification; no network."""
import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent
files = sorted(p for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ('package_manifest.json','package_checks.json'))
errors = []
manifest = []
for p in files:
    b = p.read_bytes()
    text = b.decode('utf-8')
    if '\ufffd' in text: errors.append(str(p.name)+': replacement character')
    if any(line.rstrip() != line for line in text.splitlines()): errors.append(str(p.name)+': trailing whitespace')
    if p.suffix == '.json': json.loads(text)
    if p.suffix == '.md':
        for link in re.findall(r'\]\(([^)]+)\)', text):
            if not link.startswith(('https://','http://','#')):
                target = p.parent/link.split('#')[0]
                generated_here = target in (root/'evidence'/'package_checks.json', root/'evidence'/'package_manifest.json')
                if not target.is_file() and not generated_here: errors.append(str(p.name)+': missing '+link)
    blob = hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
    manifest.append(dict(path=p.relative_to(root).as_posix(), bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), git_blob=blob))
sources = json.loads((root/'sources.json').read_text(encoding='utf-8'))
if len({s['id'] for s in sources}) != len(sources): errors.append('duplicate source ids')
for s in sources:
    if not all(s.get(k) for k in ('id','url','version','observation','rights','status','accessed_aedt')): errors.append('incomplete source '+s['id'])
pins = json.loads((root/'baseline_pins.json').read_text(encoding='utf-8'))
if not all(x['unchanged'] and not x['merged'] for x in pins['checks']): errors.append('baseline mismatch')
tests = json.loads((root/'evidence'/'test_results.json').read_text(encoding='utf-8'))
if not tests['success'] or tests['code_sha256'] != hashlib.sha256((root/'models.py').read_bytes()).hexdigest(): errors.append('test result stale/failing')
(root/'evidence'/'package_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
out=dict(success=not errors, errors=errors, indexed_files=len(files), indexed_bytes=sum(x['bytes'] for x in manifest), source_records=len(sources), frozen_prs=len(pins['checks']), scope='UTF8, JSON, local Markdown links, source completeness, pinned PR readback, model/test identity, file hashes. Not remote URL availability or scientific validity.')
(root/'evidence'/'package_checks.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2))
raise SystemExit(1 if errors else 0)
