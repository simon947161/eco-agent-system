"""Own only our temporary Chrome tree, even when the renderer dies."""
import ctypes as c
from ctypes import wintypes as w
from contextlib import contextmanager
import subprocess as sp
import sys

k = c.WinDLL("kernel32",use_last_error=True)
k.CreateJobObjectW.restype=w.HANDLE
k.SetInformationJobObject.argtypes=[w.HANDLE,w.DWORD,w.LPVOID,w.DWORD]
k.AssignProcessToJobObject.argtypes=[w.HANDLE,w.HANDLE]
k.CloseHandle.argtypes=[w.HANDLE]


class Basic(c.Structure):
    _fields_=[("per_process",c.c_int64),("per_job",c.c_int64),("flags",w.DWORD),
              ("min_ws",c.c_size_t),("max_ws",c.c_size_t),("active",w.DWORD),
              ("affinity",c.c_size_t),("priority",w.DWORD),("schedule",w.DWORD)]


class Extended(c.Structure):
    _fields_=[("basic",Basic),("io",c.c_uint64*6),("memory",c.c_size_t*4)]


@contextmanager
def browser(tmp,url):
    job=k.CreateJobObjectW(None,None)
    if not job:
        raise c.WinError(c.get_last_error())
    info=Extended()
    info.basic.flags=0x2000  # KILL_ON_JOB_CLOSE
    proc=None
    try:
        if not k.SetInformationJobObject(job,9,c.byref(info),c.sizeof(info)):
            raise c.WinError(c.get_last_error())
        # The helper cannot spawn anything until assigned to the job.
        proc=sp.Popen([sys.executable,"-I","-c",
            "import sys,subprocess;sys.exit(subprocess.call(sys.argv[1:]) if sys.stdin.read(1)=='Y' else 1)",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe","--headless","--enable-gpu",
            "--disable-background-networking","--no-first-run","--user-data-dir="+tmp,url],
            stdin=sp.PIPE,stderr=sp.DEVNULL,creationflags=sp.CREATE_NO_WINDOW)
        if not k.AssignProcessToJobObject(job,int(proc._handle)):
            raise c.WinError(c.get_last_error())
        proc.stdin.write(b"Y")
        proc.stdin.close()
        yield
    finally:
        k.CloseHandle(job)
        if proc is not None:
            proc.stdin.close()
            proc.wait(timeout=5)
