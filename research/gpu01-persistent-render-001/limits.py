"""R2 bounds. No command can extend them or undo a seal."""
import ctypes
import json
import math
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

RUN = "GPU01-283-24-R2-20261226T2050Z"
START = datetime.fromisoformat("2026-12-26T20:49:00Z").timestamp()
CUTOFF = START + (22*60-15)*60
ROOT = Path(__file__).resolve().parent
D = Path("local")
SEAL = D/"SEALED.json"
LEDGER = D/"grant.json"
slow = 0


def sealed():
    return SEAL.exists() or (ROOT/"R2_SEALED.json").exists() and Path.cwd()==ROOT


def check_bounds():
    if sealed() or not START <= time.time() < CUTOFF:
        raise InterruptedError("sealed or outside window")
    if Path.cwd()==ROOT:
        if not LEDGER.exists():
            raise InterruptedError("missing grant")
        g=json.loads(LEDGER.read_bytes())
        if (g.get("run_id")!=RUN or g.get("start")!=START or g.get("cutoff")!=CUTOFF
                or g.get("paid_aud")!=0 or g.get("codex_cap")!=14400):
            raise InterruptedError("invalid grant")


def telemetry(t,w,m,u,ram,throttled):
    global slow
    if (not all(math.isfinite(v) for v in (t,w,m,u,ram)) or not 0<t<75
            or not 0<w<=145 or not 0<m<=7000 or not 0<=u<=100
            or ram < 3*2**30 or throttled not in ("Active","Not Active")):
        raise InterruptedError("unsafe or missing telemetry")
    slow = slow+1 if throttled=="Active" else 0
    if slow>=2:
        raise InterruptedError("thermal throttling")


def sample(label,guard):
    try:
        guard()
        fields = "temperature.gpu,power.draw,memory.used,utilization.gpu,clocks_event_reasons.hw_thermal_slowdown"
        line=subprocess.check_output(["nvidia-smi","--query-gpu="+fields,
                     "--format=csv,noheader,nounits"],timeout=4,text=True)
        t,w,m,u,flag=[x.strip() for x in line.split(",")]
        status=(ctypes.c_ulonglong*8)(64)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(status):
            raise InterruptedError("RAM unavailable")
        telemetry(float(t),float(w),float(m),float(u),status[2],flag)
        guard(float(t))
        with (D/"resources.csv").open("a") as f:
            print(time.time(),label,t,w,m,u,status[2],flag,sep=",",file=f)
    except Exception as ex:
        raise InterruptedError("telemetry") from ex
