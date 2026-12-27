"""One hour of Windows worker lifecycle checks, no rendering or external traffic."""
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
import engine as e
import limits

record=e.D/"soak.json"
period=30
cycles=120


def check(ok,reason):
    if not ok:
        raise RuntimeError(reason)


def exercise(folder,number):
    def call(cmd,expected=0):
        r=subprocess.run([sys.executable,str(e.ROOT/"engine.py"),cmd],cwd=folder,
                         capture_output=True,timeout=12)
        check(r.returncode==expected and b"Traceback" not in r.stderr,cmd)
    def read():
        return json.loads((folder/"local/manifest.json").read_bytes())
    rows=[dict(id=i,output=i+".json",deps=deps,executor="fixture",seconds=10,attempts=2,
               height=1080,profile="light",cost=0,validation="json",iteration=number)
          for i,deps in zip("abcd",[[],["a"],["b"],[]])]
    (folder/"jobs.json").write_bytes(e.encode(rows))
    call("verify",1)
    call("run")
    state=read()
    (folder/"local/b.json").write_bytes(b"bad")
    call("verify",1)
    call("resume")
    fixed=read()
    check([i for i in state if state[i]!=fixed[i]]==["b","c"],"targeted recovery")
    call("seal")
    call("verify")
    check((folder/"local/SEALED.json").is_file(),"seal")


def run():
    e.safe_root()
    with e.lease():
        e.guard()
        start=time.monotonic()
        with record.open("xb") as f:
            f.write(b"{}")
        r=dict(run_id=limits.RUN,start=e.utc(),iterations=0,heartbeats=0,max_gap_s=0,
               state="RUNNING",engine_sha=e.digest((e.ROOT/"engine.py").read_bytes()))
        last=start
        def beat():
            nonlocal last
            limits.sample("soak",e.guard)
            now=time.monotonic()
            r.update(heartbeat=e.utc(),elapsed_s=round(now-start,3),
                     heartbeats=r["heartbeats"]+1,max_gap_s=round(max(r["max_gap_s"],now-last),3))
            check(now-last<45,"heartbeat gap")
            last=now
            e.save(record,e.encode(r))
        try:
            for n in range(cycles):
                beat()
                with tempfile.TemporaryDirectory() as tmp:
                    exercise(Path(tmp),n)
                r["iterations"]=n+1
                target=start+(n+1)*period
                while time.monotonic()<target:
                    beat()
                    time.sleep(max(0,min(9.5,target-time.monotonic())))
            beat()
            r["state"]="VALIDATED"
        except BaseException as exc:
            r.update(state="INTERRUPTED",failure=type(exc).__name__)
            raise
        finally:
            r["end"]=e.utc()
            e.save(record,e.encode(r))
            print(r,flush=True)


if __name__=="__main__":
    run()
