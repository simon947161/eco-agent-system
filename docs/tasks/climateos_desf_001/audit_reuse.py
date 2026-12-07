"""Read pinned Git objects and archived evidence; never import or run physical models."""
import argparse
import ast
import hashlib
import json
import subprocess
from pathlib import Path

BASE = 'cf91e4a061341bc33d16400bcf4c6a2c2817aa65'
OLD = '256f950685c0eafd3771ff1c1c8fe696de6f5d1d'
HEAD = 'a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30'
PREFIX = 'docs/tasks/climateos_adaptive_earth_relations_runtime_001/'

def run(repo, output):
    def read(ref, path):
        return subprocess.check_output(['git', '-C', str(repo), 'show', ref+':'+path])
    receipt = json.loads(read(HEAD, PREFIX+'evidence/review_closure.json'))
    checks = []
    for field, ref in [('source_hashes', HEAD), ('historical_source_hashes', OLD)]:
        for path, expected in receipt[field].items():
            actual = hashlib.sha256(read(ref, path)).hexdigest()
            if actual != expected:
                raise ValueError('source digest mismatch: '+ref+':'+path)
            checks.append({'ref': ref, 'path': path, 'sha256': actual, 'status': 'PASS'})
    shared = ['state.py', 'ports.py', 'models.py']
    inheritance = {}
    interfaces = {}
    for name in shared:
        path = 'cczps_lite/integration/earth_system_coupling/'+name
        data = read(HEAD, path)
        inheritance[path] = {'matches_pr152_baseline': data == read(BASE, path),
                              'sha256': hashlib.sha256(data).hexdigest()}
        tree = ast.parse(data)
        interfaces[path] = {n.name: [f.name for f in n.body if isinstance(f, ast.FunctionDef)]
                            for n in tree.body if isinstance(n, ast.ClassDef)}
    tests = {}
    for name in ['test_earth_relations.py', 'test_earth_system_coupling.py']:
        data = read(HEAD, 'tests/'+name)
        tests[name] = {'sha256': hashlib.sha256(data).hexdigest(),
                       'test_methods': [n.name for n in ast.walk(ast.parse(data))
                                        if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')]}
    result = {'scope': 'READ_ONLY_STATIC_AUDIT', 'pr152_baseline': BASE,
              'pr155_historical': OLD, 'pr155_current': HEAD,
              'source_digest_checks': checks, 'shared_inheritance': inheritance,
              'interfaces': interfaces, 'test_source_inventory': tests,
              'archived_test_receipt': json.loads(read(HEAD, PREFIX+'evidence/review-tests.json')),
              'archived_comparison_rows': len(receipt['rows']),
              'models_or_tests_executed_this_audit': 0, 'science': 'PENDING'}
    output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'source_digests': len(checks), 'status': 'PASS',
                      'shared_inheritance': {k:v['matches_pr152_baseline'] for k,v in inheritance.items()},
                      'models_or_tests_executed': 0}))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.repo, args.output)
