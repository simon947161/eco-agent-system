"""Bounded public-Git static inventory. No dependency install, scan or secret discovery."""
from pathlib import PurePosixPath
import hashlib
import json
import re
import subprocess
from prepare import HERE, REPO, BASE, PR209, PR239, MODULE, blob

MANIFEST = re.compile(r"(^|/)(package(?:-lock)?\.json|npm-shrinkwrap\.json|yarn\.lock|pnpm-lock\.yaml|requirements[^/]*\.txt|pyproject\.toml|poetry\.lock|uv\.lock|Pipfile(?:\.lock)?|setup\.(?:py|cfg)|Cargo\.(?:toml|lock)|go\.(?:mod|sum)|composer\.(?:json|lock)|Gemfile(?:\.lock)?)$", re.I)
EXPOSURE = r"(^|[^A-Za-z0-9_])(BN254|alt_bn128|bn128|snarkjs|circom|groth16|plonk|pairing|liboqs|ml-dsa|ml-kem|slh-dsa)([^A-Za-z0-9_]|$)"
CALLS = r"hashlib\.|createHash|createPrivateKey|createPublicKey|generateKeyPair|verifyEnvelope|verifyLog|crypto|sha256|cryptography|nacl"
CODE = {'.py','.mjs','.js','.ts','.tsx','.jsx','.go','.rs','.sol','.c','.h','.cpp'}


def files(ref):
    return subprocess.check_output(['git','ls-tree','-r','--name-only',ref],cwd=REPO,text=True,encoding='utf-8').splitlines()


def matches(ref, pattern):
    r=subprocess.run(['git','grep','-n','-I','-i','-E',pattern,ref,'--'],cwd=REPO,capture_output=True,text=True,encoding='utf-8')
    if r.returncode not in (0,1):
        raise RuntimeError('Public Git query failed; cannot interpret failure as absence')
    out=[]
    for line in r.stdout.splitlines():
        _,path,num,text=line.split(':',3)
        out.append({'path':path,'line':int(num),'text':text.strip()})
    return out


def run():
    refs={'main_baseline':BASE,'PR209':PR209,'PR239':PR239}
    records={}
    for label,ref in refs.items():
        paths=files(ref)
        code={p for p in paths if PurePosixPath(p).suffix.lower() in CODE}
        exposure=matches(ref,EXPOSURE)
        calls=matches(ref,CALLS)
        records[label]={'commit':ref,'tracked_paths':len(paths),'code_paths':len(code),
            'manifests':[p for p in paths if MANIFEST.search(p)],
            'exposure_code_matches':[m for m in exposure if m['path'] in code],
            'exposure_noncode_matches':[m for m in exposure if m['path'] not in code],
            'crypto_code_matches':[m for m in calls if m['path'] in code]}
    selected=[(BASE,'cczps_lite/engine/budget_guard.py'),(BASE,'cczps_lite/integration/bondo_passport_ledger.py'),
      (BASE,'cczps_lite/scientist_runtime/contracts.py'),(BASE,'cczps_lite/scientist_runtime/runtime.py'),
      (BASE,'cczps_lite/environmental_question_runtime/runtime.py'),(PR209,MODULE),
      (PR239,'docs/research/climateos-hybrid-trust-001/B.md'),(PR239,'docs/research/climateos-hybrid-trust-001/C.md')]
    result={'scope':'Three fixed public Git trees only; not host SCA, vulnerability scanning or all repository history',
      'exposure_regex':EXPOSURE,'manifest_regex':MANIFEST.pattern,'code_suffixes':sorted(CODE),
      'trees':records,'selected_sources':[{'commit':ref,'path':p,'sha256':hashlib.sha256(blob(ref,p)).hexdigest()} for ref,p in selected],
      'limits':['Static text matches can include comments and tests; inspect before attributing use.',
                'No manifests does not establish absence of runtime or transitive dependencies.',
                'No claim about private EcoEngine, external connectors, Git submodules or untracked installations.']}
    (HERE/'inventory.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:{f:v[f] for f in ['commit','tracked_paths','code_paths','manifests']} | {'exposure_code_matches':len(v['exposure_code_matches'])} for k,v in records.items()},indent=2))


if __name__=='__main__':
    run()
