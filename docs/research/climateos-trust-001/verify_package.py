"""Verify this public package against its exact file set and SHA-256 manifest."""
from pathlib import Path
import hashlib
import json
import sys

HERE=Path(__file__).resolve().parent
MANIFEST=HERE/'MANIFEST.sha256.json'


def files():
    return sorted(p for p in HERE.rglob('*') if p.is_file() and p!=MANIFEST and
      not {'.cache','__pycache__'}.intersection(p.relative_to(HERE).parts))


def actual():
    return {p.relative_to(HERE).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files()}


def verify():
    saved=json.loads(MANIFEST.read_text(encoding='utf-8'))
    found=actual()
    if saved.get('hash_algorithm')!='sha-256' or saved.get('files')!=found:
        raise ValueError('Package content or exact file set mismatch')
    results=json.loads((HERE/'test_results.json').read_text(encoding='utf-8'))
    rows=results['results']
    counted={s:sum(x['status']==s for x in rows) for s in ['PASS','FAIL','BLOCKED']}
    if counted!=results['summary'] or len({x['id'] for x in rows})!=len(rows):
        raise ValueError('Inconsistent result counts or duplicate test ids')
    if counted!={'PASS':43,'FAIL':0,'BLOCKED':0}:
        raise ValueError('This archived completion requires all 43 named assertion groups')
    command=json.loads((HERE/'command_record.json').read_text(encoding='utf-8'))
    if command['exit_code']!=0 or command['summary']!=counted or results['scientificAdmission']!='PENDING':
        raise ValueError('Inconsistent execution evidence or scientific promotion')
    print(json.dumps({'package':'PASS','hashed_files':len(found),'test_groups':counted,
      'remote_identity':'NOT_ESTABLISHED_BY_MANIFEST','scientific_admission':'PENDING'},indent=2))


if __name__=='__main__':
    if sys.argv[1:]==['--write']:
        MANIFEST.write_text(json.dumps({'hash_algorithm':'sha-256','scope':'This directory except manifest/cache/pycache',
          'files':actual()},indent=2)+'\n',encoding='utf-8',newline='\n')
    elif sys.argv[1:]:
        raise SystemExit('Use no arguments to verify; --write is for the package author only')
    verify()
