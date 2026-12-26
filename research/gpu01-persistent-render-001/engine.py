import tempfile, math, limits
import os, sys, time, json, hashlib, re, shutil, msvcrt
from pathlib import Path
from datetime import datetime, timezone
from graphlib import TopologicalSorter

ROOT = Path(__file__).resolve().parent
D = Path("local")
STOP = D/"STOP"
STATE = D/"manifest.json"
deadline = limits.CUTOFF

def utc():
    return datetime.now(timezone.utc).isoformat()

def digest(b):
    return hashlib.sha256(b).hexdigest()

def save(p,b):
    fd,name=tempfile.mkstemp(dir=p.parent)
    t=Path(name)
    if t.is_symlink() or p.is_symlink():
        raise ValueError("link")
    with os.fdopen(fd,"wb") as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    for retry in range(8):
        try:
            os.replace(t,p)
            return
        except PermissionError:
            if retry==7:
                raise
            time.sleep(.02*(retry+1))

def read_state():
    for retry in range(8):
        try:
            return json.loads(STATE.read_bytes())
        except FileNotFoundError:
            return {}
        except PermissionError:
            if retry==7:
                raise
            time.sleep(.02)


def encode(x):
    return json.dumps(x,sort_keys=True,indent=2).encode()

def plan(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=512:
        raise ValueError("size")
    jobs = {}
    for j in rows:
        i = j["id"]
        gpu = j["executor"] == "webgl"
        movie = j["executor"]=="movie"
        if (type(j.get("approval",False))!=bool or type(j["cost"])!=int
            or not isinstance(j["deps"],list) or not all(type(d)==str for d in j["deps"])
            or type(j["attempts"])!=int or type(j["seconds"])!=int
            or i=="manifest" or (i=="grant" or i=="request")
            or j["profile"] != ("singleGPU" if gpu or movie else "light")
            or not re.fullmatch("[a-z][a-z0-9]{0,35}",i) or os.path.isreserved(i)
            or i in jobs or j["cost"] != 0 or j["executor"] not in ("fixture","webgl","movie")
            or j["output"] != i+(".mp4" if movie else ".png" if gpu else ".json")
            or j["validation"] != ("mp4" if movie else "png" if gpu else "json")
            or j["height"] not in (720,1080) or not 0 < j["seconds"] <= (90 if movie else 30)
            or j["attempts"] not in (1,2) or len(set(j["deps"])) != len(j["deps"])):
            raise ValueError(i)
        if movie and (i!="twilight" or j["deps"]!=[f"frame{k:03d}" for k in range(120)]):
            raise ValueError("sequence")
        jobs[i] = j
    order = TopologicalSorter({i:j["deps"] for i,j in jobs.items()}).static_order()
    if any(d not in jobs for j in rows for d in j["deps"]):
        raise ValueError("missing")
    return [jobs[i] for i in order]

def guard(temp=0, free=None):
    limits.check_bounds()
    disk = shutil.disk_usage(".")
    if STOP.exists() or time.time() >= deadline:
        raise InterruptedError("stop")
    if not 0 <= temp < 75 or (disk.free if free is None else free) < disk.total*.2+2**30:
        raise InterruptedError("resource")

def valid(j,b,key):
    if j["validation"] == "mp4":
        if b[4:8]!=b"ftyp" or b"moov" not in b or b"avc1" not in b:
            raise ValueError("movie")
    elif j["validation"] == "png":
        from render import decode
        decode(b,j["height"])
    elif json.loads(b) != {"input":key}:
        raise ValueError("fixture")

def safe_root():
    D.mkdir(exist_ok=True)
    if D.resolve()!=Path.cwd()/D or any(p.is_symlink() or p.is_junction() for p in D.iterdir()):
        raise ValueError("unsafe root")

def lease():
    lock=(D/"lease").open("a+b")
    lock.seek(0)
    try:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    except Exception:
        lock.close()
        raise
    return lock


def main(cmd):
    safe_root()
    if cmd in ("stop","pause"):
        STOP.touch()
        return
    state = read_state()
    if cmd=="status":
        print(encode(dict(run_id=limits.RUN,sealed=limits.sealed(),nodes=state)).decode())
        return
    jobs=plan(json.loads(Path("jobs.json").read_bytes()))
    if cmd=="plan":
        print([j["id"] for j in jobs])
        return
    if cmd=="seal":
        with lease():
            if not limits.sealed():
                save(limits.SEAL,encode(dict(run_id=limits.RUN,state="SEALED",utc=utc(),
                                             manifest=digest(encode(state)))))
        return
    if cmd not in ("run","resume","verify"):
        raise ValueError(cmd)
    with lease():
        if cmd!="verify":
            limits.check_bounds()
            if any(j["executor"]!="fixture" for j in jobs):
                if Path.cwd()!=ROOT:
                    raise PermissionError("GPU only in authorized worktree")
                grant=json.loads(limits.LEDGER.read_bytes())
                if grant.get("jobs_sha256")!=digest(encode(jobs)):
                    raise PermissionError("manifest differs from grant")
        return process(cmd,jobs)


def process(cmd,jobs):
    state = read_state()
    if cmd=="resume":
        STOP.unlink(missing_ok=True)
    dirty=set()
    seen=set()
    for j in jobs:
        i=j["id"]
        path=D/j["output"]
        old=state.get(i,{})
        src=[ROOT/"engine.py",ROOT/"limits.py"]
        if j["executor"]=="webgl":
            src += [ROOT/"earth-v2.html",ROOT/"render.py",ROOT/"browser_job.py"]
        elif j["executor"]=="movie":
            src += [ROOT/"encode.html",ROOT/"movie.py",ROOT/"browser_job.py"]
        key=digest(encode([j,[digest(p.read_bytes()) for p in src],
                           [state.get(d,{}).get("sha256") for d in j["deps"]]]))
        if old.get("state")=="VALIDATED" and old.get("input")==key and not dirty.intersection(j["deps"]) and path.is_file():
            try:
                b=path.read_bytes()
                valid(j,b,key)
                if digest(b)==old["sha256"] and old["sha256"] not in seen:
                    seen.add(old["sha256"])
                    continue
            except Exception:
                pass
        dirty.add(i)
        if cmd=="verify":
            print(i,"NOT_RUN" if not old else "DEPENDENCY" if dirty.intersection(j["deps"]) else "INVALID")
            continue
        guard()
        attempts=old.get("attempt",0) if old.get("input")==key and old.get("state") in ("RUNNING","RETRYABLE","FAILED") else 0
        r=state[i]=dict(input=key,state="QUEUED",attempt=attempts,progress=0,pid=os.getpid())
        def mark(s,**extra):
            allowed={"QUEUED":["READY","BLOCKED","WAITING_APPROVAL","FAILED"],
                     "READY":["RUNNING"],"RUNNING":["RUNNING","VALIDATED","CANCELLED","FAILED","RETRYABLE"],
                     "RETRYABLE":["READY"]}
            if s not in allowed[r["state"]]:
                raise ValueError("transition")
            updated={**r,**extra,"state":s,"heartbeat":utc()}
            save(STATE,encode(dict(state,**{i:updated})))
            r.update(updated)
        if any(state[d]["state"]!="VALIDATED" for d in j["deps"]):
            mark("BLOCKED")
            continue
        if j.get("approval",False):
            mark("WAITING_APPROVAL")
            continue
        if attempts>=j["attempts"]:
            mark("FAILED",failure=old.get("failure","attempt limit"))
            continue
        for a in range(attempts,j["attempts"]):
            mark("READY")
            start=time.monotonic()
            mark("RUNNING",start=utc(),attempt=a+1)
            def beat():
                guard()
                elapsed=time.monotonic()-start
                if elapsed>=j["seconds"]:
                    raise TimeoutError()
                mark("RUNNING",progress=max(r["progress"],min(.99,elapsed/j["seconds"])))
            try:
                beat()
                meta={}
                if j["executor"]=="fixture":
                    until=start+min(5,j.get("delay",0))
                    while time.monotonic()<until:
                        time.sleep(.1)
                        beat()
                    b=encode({"input":key})
                elif j["executor"]=="movie":
                    from movie import assemble
                    b,meta=assemble(state,beat,guard)
                else:
                    from render import render
                    b,meta=render(j,beat,guard)
                valid(j,b,key)
                sha=digest(b)
                if sha in seen:
                    raise ValueError("duplicate")
                beat()
                save(path,b)
                seen.add(sha)
                mark("VALIDATED",sha256=sha,progress=1,end=utc(),runtime=time.monotonic()-start,metrics=meta)
                print(i,sha[:10],meta,flush=True)
                break
            except (InterruptedError,KeyboardInterrupt):
                mark("CANCELLED",end=utc(),failure="stop/resource")
                raise
            except Exception as e:
                print(i,repr(e),flush=True)
                last=a+1==j["attempts"]
                mark("FAILED" if last else "RETRYABLE",failure=type(e).__name__,end=utc())
                if not last:
                    time.sleep(1)
    if cmd=="verify":
        print("invalid",sorted(dirty))
        return bool(dirty)
    return any(state[j["id"]]["state"]!="VALIDATED" for j in jobs)

if __name__=="__main__":
    sys.exit(main(sys.argv[1]))


