"""One Windows research worker/thread; allowlisted public metadata only.
No observations, authentication, contact, model execution or subprocesses.
"""
import ctypes, hashlib, html, json, re, sys, time, urllib.request
from ctypes import wintypes as W
from datetime import datetime, timezone
from pathlib import Path
R=Path(__file__).parent; C=R/'cache'; C.mkdir(exist_ok=True)
CAP=536870912; BYTE_CAP=10485760; DEADLINE=datetime.fromisoformat('2026-12-08T07:30:32+00:00')
k=ctypes.WinDLL('kernel32',use_last_error=True)
k.CreateJobObjectW.argtypes=[ctypes.c_void_p,W.LPCWSTR]; k.CreateJobObjectW.restype=W.HANDLE
k.SetInformationJobObject.argtypes=[W.HANDLE,ctypes.c_int,ctypes.c_void_p,W.DWORD]; k.SetInformationJobObject.restype=W.BOOL
k.AssignProcessToJobObject.argtypes=[W.HANDLE,W.HANDLE]; k.AssignProcessToJobObject.restype=W.BOOL
k.GetCurrentProcess.restype=W.HANDLE
class BASIC(ctypes.Structure):
 _fields_=[('PerProcessUserTimeLimit',ctypes.c_longlong),('PerJobUserTimeLimit',ctypes.c_longlong),('LimitFlags',W.DWORD),('MinimumWorkingSetSize',ctypes.c_size_t),('MaximumWorkingSetSize',ctypes.c_size_t),('ActiveProcessLimit',W.DWORD),('Affinity',ctypes.c_size_t),('PriorityClass',W.DWORD),('SchedulingClass',W.DWORD)]
class IO(ctypes.Structure):
 _fields_=[(n,ctypes.c_ulonglong) for n in ['ReadOperationCount','WriteOperationCount','OtherOperationCount','ReadTransferCount','WriteTransferCount','OtherTransferCount']]
class EXT(ctypes.Structure):
 _fields_=[('BasicLimitInformation',BASIC),('IoInfo',IO),('ProcessMemoryLimit',ctypes.c_size_t),('JobMemoryLimit',ctypes.c_size_t),('PeakProcessMemoryUsed',ctypes.c_size_t),('PeakJobMemoryUsed',ctypes.c_size_t)]
class MEM(ctypes.Structure):
 _fields_=[('cb',W.DWORD),('PageFaultCount',W.DWORD)]+[(n,ctypes.c_size_t) for n in ['PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage','PrivateUsage']]
job=k.CreateJobObjectW(None,None);lim=EXT();lim.BasicLimitInformation.LimitFlags=0x100|0x8;lim.BasicLimitInformation.ActiveProcessLimit=1;lim.ProcessMemoryLimit=CAP
if not job or not k.SetInformationJobObject(job,9,ctypes.byref(lim),ctypes.sizeof(lim)) or not k.AssignProcessToJobObject(job,k.GetCurrentProcess()):raise OSError(ctypes.get_last_error(),'Memory/process guard not established; STOP')
ps=ctypes.WinDLL('psapi',use_last_error=True);ps.GetProcessMemoryInfo.argtypes=[W.HANDLE,ctypes.c_void_p,W.DWORD]
def memory():
 m=MEM();m.cb=ctypes.sizeof(m)
 if not ps.GetProcessMemoryInfo(k.GetCurrentProcess(),ctypes.byref(m),m.cb):raise OSError(ctypes.get_last_error())
 return {'peak_working_set_bytes':m.PeakWorkingSetSize,'peak_commit_bytes':m.PeakPagefileUsage,'private_bytes':m.PrivateUsage}
def ledger():return [json.loads(x) for x in (C/'http_log.jsonl').read_text().splitlines()] if (C/'http_log.jsonl').exists() else []
def check_caps():
 if datetime.now(timezone.utc)>=DEADLINE:raise RuntimeError('30-minute deadline reached')
 if sum(x.get('bytes_read',0) for x in ledger())>=BYTE_CAP:raise RuntimeError('aggregate byte cap reached')
 if sum(p.stat().st_size for p in R.rglob('*') if p.is_file())>=BYTE_CAP:raise RuntimeError('output cap reached')
 if memory()['peak_commit_bytes']>=CAP:raise RuntimeError('memory cap reached')
allow=json.loads((R/'metadata_allowlist.json').read_text(encoding='utf8'))
for item in allow:
 if any(x['id']==item['id'] for x in ledger()):continue
 check_caps();start=time.monotonic(); rec={**item,'method':'GET','authenticated':False,'start_utc':datetime.now(timezone.utc).isoformat(),'observation_values_requested':False}
 try:
  if any(x in item['url'] for x in ['.ascii','.dods','fileServer']) or item['url'].endswith('.nc'):raise RuntimeError('Observation/full-file URL denied')
  budget=min(item['limit_bytes'],BYTE_CAP-sum(x.get('bytes_read',0) for x in ledger()))
  req=urllib.request.Request(item['url'],headers={'User-Agent':'ClimateOS-C1-public-prerequisite-inspection/1.0'})
  with urllib.request.urlopen(req,timeout=min(15,(DEADLINE-datetime.now(timezone.utc)).total_seconds())) as response:
   rec.update(status=response.status,final_url=response.url,content_type=response.headers.get('Content-Type'),content_length_header=response.headers.get('Content-Length'))
   if 'auth.' in response.url or 'login' in response.url.lower():raise RuntimeError('Authentication boundary; STOP')
   raw=response.read(budget+1);rec['bytes_read']=len(raw)
   if len(raw)>budget:raise RuntimeError('Response exceeded bounded metadata allowance; STOP')
   rec['sha256']=hashlib.sha256(raw).hexdigest();(C/(item['id']+'.raw')).write_bytes(raw)
   txt=raw.decode('utf8',errors='replace');txt=re.sub(r'<!--[\s\S]*?-->|<script[\s\S]*?</script>|<style[\s\S]*?</style>','',txt,flags=re.I)
   txt=html.unescape(re.sub(r'<[^>]+>','\n',txt));txt='\n'.join(x.strip() for x in txt.splitlines() if x.strip())
   (C/(item['id']+'.txt')).write_text(txt,encoding='utf8')
 except Exception as e:rec['error']=str(e)
 rec.update(end_utc=datetime.now(timezone.utc).isoformat(),wall_seconds=time.monotonic()-start,**memory(),memory_limit_enforced_bytes=CAP,job_active_process_limit=1,worker_threads=1)
 with (C/'http_log.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(rec)+'\n')
 print(json.dumps(rec),flush=True)
 if rec.get('error'):raise RuntimeError('Prerequisite request failed; stopped without automatic retries')
 check_caps()
