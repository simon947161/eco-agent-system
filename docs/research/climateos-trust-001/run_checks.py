"""Run and retain the bounded checks. No downloads or external subprocesses except Git/Node."""
from datetime import datetime, timezone
import json
import subprocess
import sys
from prepare import HERE, REPO, BASE, PR209, PR239, prepare
from inventory import run as inventory


def run():
    started=datetime.now(timezone.utc).isoformat()
    prepare()
    inventory()
    proc=subprocess.run(['node','docs/research/climateos-trust-001/checks.mjs'],cwd=REPO,capture_output=True,text=True,encoding='utf-8')
    # Retain structured assertions, not local exception traces/paths or ephemeral keys.
    try:
        result=json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise RuntimeError('Check runner failed before structured results; inspect locally, do not claim PASS') from None
    (HERE/'test_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    record={'started_at_utc':started,'finished_at_utc':datetime.now(timezone.utc).isoformat(),
      'command':'python docs/research/climateos-trust-001/run_checks.py','node_command':proc.args,
      'base':BASE,'reuse_heads':{'PR209':PR209,'PR239':PR239},'exit_code':proc.returncode,
      'summary':result['summary'],'scope':'OFFLINE_SYNTHETIC_ONLY','incremental_external_spend_aud':0,
      'prior_suites_recounted':False,'network_calls_by_runner':0,'scientific_admission':'PENDING'}
    (HERE/'command_record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(record,indent=2))
    return proc.returncode


if __name__=='__main__':
    sys.exit(run())
