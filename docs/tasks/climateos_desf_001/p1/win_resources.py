"""Process-local Windows resource enforcement; no host configuration changes."""
import ctypes as C
from ctypes import wintypes as W
import os

if os.name != "nt":
    raise RuntimeError("WINDOWS_RESOURCE_GUARD_REQUIRED")
K=C.WinDLL("kernel32",use_last_error=True)
P=C.WinDLL("psapi",use_last_error=True)
SIZE=C.c_size_t
class FILETIME(C.Structure):
    _fields_=[("low",W.DWORD),("high",W.DWORD)]
class COUNTERS(C.Structure):
    _fields_=[("cb",W.DWORD),("PageFaultCount",W.DWORD),("PeakWorkingSetSize",SIZE),("WorkingSetSize",SIZE),
              ("QuotaPeakPagedPoolUsage",SIZE),("QuotaPagedPoolUsage",SIZE),
              ("QuotaPeakNonPagedPoolUsage",SIZE),("QuotaNonPagedPoolUsage",SIZE),
              ("PagefileUsage",SIZE),("PeakPagefileUsage",SIZE)]
class BASIC(C.Structure):
    _fields_=[("PerProcessUserTimeLimit",C.c_longlong),("PerJobUserTimeLimit",C.c_longlong),
              ("LimitFlags",W.DWORD),("MinimumWorkingSetSize",SIZE),("MaximumWorkingSetSize",SIZE),
              ("ActiveProcessLimit",W.DWORD),("Affinity",SIZE),("PriorityClass",W.DWORD),("SchedulingClass",W.DWORD)]
class IO(C.Structure):
    _fields_=[(name,C.c_ulonglong) for name in ("ReadOperationCount","WriteOperationCount","OtherOperationCount",
                                             "ReadTransferCount","WriteTransferCount","OtherTransferCount")]
class EXTENDED(C.Structure):
    _fields_=[("BasicLimitInformation",BASIC),("IoInfo",IO),("ProcessMemoryLimit",SIZE),("JobMemoryLimit",SIZE),
              ("PeakProcessMemoryUsed",SIZE),("PeakJobMemoryUsed",SIZE)]
K.GetCurrentProcess.restype=W.HANDLE
K.GetProcessTimes.argtypes=[W.HANDLE,C.POINTER(FILETIME),C.POINTER(FILETIME),C.POINTER(FILETIME),C.POINTER(FILETIME)]
P.GetProcessMemoryInfo.argtypes=[W.HANDLE,C.POINTER(COUNTERS),W.DWORD]
K.SetProcessWorkingSetSizeEx.argtypes=[W.HANDLE,SIZE,SIZE,W.DWORD]
K.GetProcessWorkingSetSizeEx.argtypes=[W.HANDLE,C.POINTER(SIZE),C.POINTER(SIZE),C.POINTER(W.DWORD)]
K.CreateJobObjectW.argtypes=[W.LPVOID,W.LPCWSTR];K.CreateJobObjectW.restype=W.HANDLE
K.SetInformationJobObject.argtypes=[W.HANDLE,C.c_int,W.LPVOID,W.DWORD]
K.AssignProcessToJobObject.argtypes=[W.HANDLE,W.HANDLE]
K.CloseHandle.argtypes=[W.HANDLE]

def ok(result):
    if not result:
        raise C.WinError(C.get_last_error())

def measure(handle=None):
    handle=handle or K.GetCurrentProcess()
    a,b,k,u=FILETIME(),FILETIME(),FILETIME(),FILETIME()
    ok(K.GetProcessTimes(handle,C.byref(a),C.byref(b),C.byref(k),C.byref(u)))
    counter=COUNTERS();counter.cb=C.sizeof(counter)
    ok(P.GetProcessMemoryInfo(handle,C.byref(counter),counter.cb))
    ticks=lambda t:(t.high<<32)+t.low
    return {"cpu_s":(ticks(k)+ticks(u))/1e7,"user_cpu_s":ticks(u)/1e7,
            "kernel_cpu_s":ticks(k)/1e7,"peak_working_set_bytes":counter.PeakWorkingSetSize,
            "working_set_bytes":counter.WorkingSetSize,"peak_commit_bytes":counter.PeakPagefileUsage}

def limit_working_set(handle,maximum):
    ok(K.SetProcessWorkingSetSizeEx(handle,1024*1024,maximum,0x00000006))
    low,high,flags=SIZE(),SIZE(),W.DWORD()
    ok(K.GetProcessWorkingSetSizeEx(handle,C.byref(low),C.byref(high),C.byref(flags)))
    if not (flags.value&4 and high.value<=maximum):
        raise RuntimeError("HARD_WORKING_SET_LIMIT_NOT_VERIFIED")
    return {"maximum_bytes":high.value,"flags":flags.value,"hard_max_enabled":True}

def protect_worker(handle):
    ws=limit_working_set(handle,512*1024*1024)
    job=K.CreateJobObjectW(None,None);ok(job)
    cfg=EXTENDED()
    cfg.BasicLimitInformation.PerProcessUserTimeLimit=50*10000000
    cfg.BasicLimitInformation.LimitFlags=0x00000002|0x00000100|0x00002000
    cfg.ProcessMemoryLimit=512*1024*1024
    try:
        ok(K.SetInformationJobObject(job,9,C.byref(cfg),C.sizeof(cfg)))
        ok(K.AssignProcessToJobObject(job,handle))
    except Exception:
        K.CloseHandle(job)
        raise
    return job,{"hard_working_set":ws,"job_user_cpu_s":50,"job_commit_limit_bytes":512*1024*1024,
                "kill_on_job_close":True}
