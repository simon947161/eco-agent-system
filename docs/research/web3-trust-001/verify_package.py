"""Independent offline artifact, semantic mapping and deterministic replay checks.

With --write-manifest explicitly capture byte hashes after approved edits. Normal
verification never updates expected hashes. No network, upstream execution or keys.
"""
from pathlib import Path
import csv,hashlib,json,subprocess,sys
H=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def artefacts():
 return sorted(p for p in H.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='MANIFEST.sha256.json')
if '--write-manifest' in sys.argv:
 (H/'MANIFEST.sha256.json').write_text(json.dumps({p.relative_to(H).as_posix():digest(p) for p in artefacts()},indent=2)+'\n',encoding='utf-8')
 print('Manifest explicitly written');sys.exit(0)
m=json.loads((H/'MANIFEST.sha256.json').read_text())
assert set(m)=={p.relative_to(H).as_posix() for p in artefacts()},'Unexpected/missing artifact'
for rel,v in m.items():assert digest(H/rel)==v,'Changed bytes: '+rel
passport=json.loads((H/'inputs/heat-p1-passport.json').read_text())
assert digest(H/'inputs/heat-p1-ledger.json')==passport['outputs_sha256']['P1_ENERGY_EXERGY_CARBON_LEDGER.json']
with (H/'CARBONOS_FIELD_MAPPING.csv').open(encoding='utf-8') as f:rows=list(csv.DictReader(f))
source=json.loads((H/'inputs/carbonos-entity-schema.json').read_text())
assert {r['carbonos_field'] for r in rows if not r['carbonos_field'].startswith('MISSING:')}==set(source['required_fields'])
assert len(rows)==40 and len({r['carbonos_field'] for r in rows})==40
assert all(r['legal_status']!='ISSUED' for r in rows)
original=(H/'results/synthetic-evidence.json').read_bytes()
receipt=(H/'results/demo-receipt.json').read_bytes()
r=subprocess.run(['node',str(H/'demo/run.mjs')],capture_output=True,text=True)
assert r.returncode==0,r.stderr
assert (H/'results/synthetic-evidence.json').read_bytes()==original,'Non-deterministic package'
assert (H/'results/demo-receipt.json').read_bytes()==receipt,'Non-deterministic receipt'
print('PASS: '+str(len(m))+' artifact hashes; all32 source fields+8gaps; frozen P1 output digest; byte-identical synthetic replay')
