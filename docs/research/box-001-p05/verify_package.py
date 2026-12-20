"""Artifact consistency checks; no network or production access."""
import ast
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parent
EXCLUDED={'evidence/package_manifest.json','evidence/package_checks.json'}


def bad_constant(value):
    raise ValueError('non-standard JSON constant:'+value)


def main():
    entries=[]; links=0; json_count=0; python_count=0
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file():
            continue
        rel=p.relative_to(ROOT).as_posix()
        if '__pycache__' in p.parts:
            raise ValueError('unexpected bytecode artifact')
        if p.is_symlink() or not p.resolve().is_relative_to(ROOT):
            raise ValueError('path escape')
        if rel in EXCLUDED:
            continue
        if p.suffix not in ('.md','.json','.py','.txt'):
            raise ValueError('unplanned file:'+rel)
        raw=p.read_bytes(); txt=raw.decode('utf-8')
        if '\ufffd' in txt or '\x00' in txt or txt.startswith('\ufeff'):
            raise ValueError('encoding:'+rel)
        if p.suffix=='.json':
            json.loads(txt,parse_constant=bad_constant); json_count+=1
        if p.suffix=='.py':
            ast.parse(txt); python_count+=1
        if p.suffix=='.md':
            for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',txt):
                if target.startswith(('https://','http://','#')):
                    continue
                file=target.split('#')[0]
                if file and not (p.parent/file).is_file():
                    raise ValueError('broken local link:'+rel+':'+target)
                links+=1
        entries.append(dict(path=rel,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                            git_blob=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()))
    tests=json.loads((ROOT/'evidence/test_results.json').read_text(encoding='utf-8'))
    assert tests['success'] and tests['tests_run']==26 and tests['failures']==tests['errors']==0
    frozen=json.loads((ROOT/'evidence/frozen_heads.json').read_text(encoding='utf-8'))
    assert len(frozen['checks'])==14 and all(x['unchanged'] and x['draft'] and not x['merged'] for x in frozen['checks'])
    upstream=json.loads((ROOT/'evidence/upstream_verification.json').read_text(encoding='utf-8'))
    assert len(upstream['files'])==3 and all(x['matched'] for x in upstream['files'])
    cost=json.loads((ROOT/'evidence/cost_results.json').read_text(encoding='utf-8'))
    assert len(cost['p0_sensitivity'])==60
    assert cost['asymmetric_custom_failure_stress']['conditional_crossover'] is None
    brief=(ROOT/'FOUNDER_BRIEF_ZH.md').read_text(encoding='utf-8')
    for row in cost['full_system']:
        expected=f"{row['fully_allocated_3y_ex_gst']:.2f}"
        assert expected in brief or row['route']=='A2' and row['gateway_zones']==1, expected
    assert cost['crossovers'][1]['conditional_crossover_units']==434
    cfg=json.loads((ROOT/'inputs.json').read_text(encoding='utf-8'))
    assert cfg['assumptions']['common_independent_validation_nre']==30000
    manifest=dict(scope='docs/research/box-001-p05 only',files=entries,
                  count=len(entries),bytes=sum(x['bytes'] for x in entries),
                  self_reference_excluded=sorted(EXCLUDED))
    checks=dict(success=True,manifest_entries=len(entries),json_files=json_count,python_ast_files=python_count,
                local_markdown_links=links,upstream_hashes=3,frozen_heads=14,new_test_methods=26,
                cost_sensitivity_rows=60,brief_numbers_match=True,
                scope='Static artifact/link/hash consistency, not scientific validation or remote delivery')
    for name,data in [('package_manifest.json',manifest),('package_checks.json',checks)]:
        (ROOT/'evidence'/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(checks))


if __name__=='__main__': main()
