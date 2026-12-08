"""Apply the same Windows guards to one offline script, in this process."""
import runpy,sys,json,time,hashlib
from pathlib import Path
# Reuse our exact guard definitions, stopping before the network execution block.
source=(Path(__file__).parent/'inspect_prerequisites.py').read_text(encoding='utf8')
guard_source=source.split('allow=json.loads',1)[0]
namespace={'__file__':str(Path(__file__).parent/'inspect_prerequisites.py'),'__name__':'c1_resource_guard'}
exec(compile(guard_source,'c1_resource_guard','exec'),namespace)
namespace['check_caps']()
target=Path(sys.argv[1]).resolve();root=Path(__file__).parent.resolve()
if not target.is_relative_to(root) or target.name not in ['assemble.py','validate_package.py','finalize.py']:
 raise RuntimeError('Only own offline assembly or checker allowed')
started=time.monotonic();sys.argv=[str(target)]+sys.argv[2:]
runpy.run_path(str(target),run_name='__main__')
namespace['check_caps']()
record={'script':target.name,'script_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'elapsed_seconds':time.monotonic()-started,'memory_limit_enforced_bytes':536870912,'job_active_process_limit':1,'worker_threads':1,**namespace['memory']()}
with (root/'cache/offline_resources.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(record)+'\n')
print(json.dumps(record))
