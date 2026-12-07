"""Single-pass bounded P1 supervisor. No retry; preserve first failure."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
from win_resources import K,measure,limit_working_set,protect_worker

def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()
def encode(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n"
def size(path):
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
def hashes():
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.iterdir())
            if p.is_file() and (p.suffix==".py" or p.name in ("protocol.json","runtime_sources.json","PREREGISTRATION.md"))}

def worker(args):
    # Wait for the parent to establish process-local hard limits before imports/calculation.
    if sys.stdin.readline().strip()!="RUN":
        raise RuntimeError("RESOURCE_GUARD_HANDSHAKE_REQUIRED")
    started=stamp();wall=time.perf_counter()
    try:
        from experiment import execute
        result=execute(args.runtime,args.scenario,args.cells)
        result.update(started_utc=started,finished_utc=stamp(),worker_wall_s=time.perf_counter()-wall,
                      worker_resources=measure())
        print(encode(result),end="",flush=True)
    except Exception as e:
        result={"case":args.scenario+"_n"+str(args.cells),"status":"FAIL_STOP",
                "exception":type(e).__name__,"message":str(e),"started_utc":started,"finished_utc":stamp(),
                "worker_resources":measure(),"traceback":traceback.format_exc()}
        print(encode(result),end="",flush=True)
        traceback.print_exc(file=sys.stderr)
        return 1
    return 0

def supervisor(args):
    if not args.registration_commit or len(args.registration_commit)!=40:
        raise RuntimeError("REMOTE_PREREGISTRATION_COMMIT_REQUIRED")
    protocol=json.loads((HERE/"protocol.json").read_text(encoding="utf-8"))
    output=HERE/"evidence"/"run"
    output.mkdir(parents=True,exist_ok=False)  # Refuse overwriting/rerunning any prior attempt.
    start_cpu=measure()["cpu_s"];wall=time.perf_counter()
    parent_limit=limit_working_set(K.GetCurrentProcess(),256*1024*1024)
    frozen=hashes()
    summary={"status":"RUNNING","started_utc":stamp(),"preregistration_commit":args.registration_commit,
             "preregistered_file_sha256":frozen,"python":sys.version,"platform":sys.platform,
             "parent_hard_working_set":parent_limit,"cases":[],"failures":[],
             "science":"PENDING","real_data_admitted":False,"forecast_skill":None,"incremental_paid_AUD":0}
    (output/"execution_start.json").write_text(encode(summary),encoding="utf-8")
    completed_cpu=0.
    case_id=None
    try:
        for scenario in protocol["scenarios"]:
            for n in protocol["resolutions"]:
                case_id=scenario["id"]+"_n"+str(n)
                process=None;latest=None;guard=None
                if completed_cpu+measure()["cpu_s"]-start_cpu>=550:raise RuntimeError("TOTAL_CPU_GUARD")
                if size(HERE)>=20*1024*1024:raise RuntimeError("OUTPUT_GUARD")
                command=[sys.executable,"-B",str(HERE/"run.py"),"--worker","--runtime",str(args.runtime),
                         "--scenario",scenario["id"],"--cells",str(n)]
                begin=time.perf_counter();job=None;latest=None;process=None
                with (output/(case_id+".json")).open("wb") as stdout,(output/(case_id+".stderr.txt")).open("wb") as stderr:
                    process=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=stdout,stderr=stderr,
                                             creationflags=subprocess.CREATE_NO_WINDOW)
                    try:
                        job,guard=protect_worker(int(process._handle))
                        process.stdin.write(b"RUN\n");process.stdin.flush();process.stdin.close()
                        while process.poll() is None:
                            latest=measure(int(process._handle))
                            total=completed_cpu+latest["cpu_s"]+measure()["cpu_s"]-start_cpu
                            if latest["cpu_s"]>=50 or time.perf_counter()-begin>=50:raise RuntimeError("CASE_RESOURCE_GUARD")
                            if total>=550:raise RuntimeError("TOTAL_CPU_GUARD")
                            if size(HERE)>=20*1024*1024:raise RuntimeError("OUTPUT_GUARD")
                            time.sleep(.01)
                        # The process handle remains valid after exit.
                        try:latest=measure(int(process._handle))
                        except OSError:pass
                    finally:
                        if process.poll() is None:
                            process.kill();process.wait(timeout=5)
                        if job:K.CloseHandle(job)
                data=json.loads((output/(case_id+".json")).read_text(encoding="utf-8"))
                wr=data.get("worker_resources",{})
                cpu=max((latest or {}).get("cpu_s",0.),wr.get("cpu_s",0.))
                peak=max((latest or {}).get("peak_working_set_bytes",0),wr.get("peak_working_set_bytes",0))
                completed_cpu+=cpu
                record={"case":case_id,"status":data.get("status"),"exit_code":process.returncode,
                        "cpu_s":cpu,"wall_s":time.perf_counter()-begin,"peak_working_set_bytes":peak,
                        "guard":guard,"stdout":case_id+".json","stderr":case_id+".stderr.txt"}
                summary["cases"].append(record)
                (output/"progress.json").write_text(encode(summary),encoding="utf-8")
                print(json.dumps(record,sort_keys=True),flush=True)
                if process.returncode or data.get("status")!="PASS":raise RuntimeError("CASE_FAILED:"+case_id)
                if cpu>60 or peak+measure()["peak_working_set_bytes"]>1024**3:raise RuntimeError("MEASURED_RESOURCE_CAP")
        errors=[]
        for n in protocol["resolutions"]:
            row=json.loads((output/("S04_n"+str(n)+".json")).read_text(encoding="utf-8"))
            errors.append(row["checks"]["temperature_Linf_K"])
        ratios=[a/b for a,b in zip(errors,errors[1:])]
        if not all(r>=3.2 for r in ratios):raise AssertionError("DIFFUSION_CONVERGENCE_FAILED")
        if hashes()!=frozen:raise AssertionError("PREREGISTERED_FILES_CHANGED_DURING_RUN")
        summary["diffusion_convergence"]={"Linf_K":errors,"ratios":ratios,"required_min_ratio":3.2}
        summary["status"]="PASS"
    except Exception as e:
        summary["status"]="FAIL_STOP"
        if case_id and process is not None and not any(r["case"]==case_id for r in summary["cases"]):
            cpu=(latest or {}).get("cpu_s",0.)
            completed_cpu+=cpu
            summary["cases"].append({"case":case_id,"status":"FAIL_STOP","exit_code":process.returncode,
                                     "cpu_s":cpu,"peak_working_set_bytes":(latest or {}).get("peak_working_set_bytes",0),
                                     "resource_measurement":"last available sample; interrupted case", "guard":guard})
        summary["failures"].append({"case":case_id,"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
    parent=measure()
    summary.update(finished_utc=stamp(),wall_s=time.perf_counter()-wall,worker_cpu_sum_s=completed_cpu,
                   supervisor_cpu_s=parent["cpu_s"]-start_cpu,total_cpu_s=completed_cpu+parent["cpu_s"]-start_cpu,
                   supervisor_peak_working_set_bytes=parent["peak_working_set_bytes"],
                   combined_peak_working_set_upper_bound_bytes=parent["peak_working_set_bytes"]+max([r["peak_working_set_bytes"] for r in summary["cases"]]+[0]),
                   delivery_bytes_at_run_end=size(HERE),attempted_worker_cases=len(summary["cases"]),
                   reruns=0)
    if summary["total_cpu_s"]>600 or summary["delivery_bytes_at_run_end"]>25*1024*1024:
        summary["status"]="FAIL_STOP";summary["failures"].append({"message":"FINAL_RESOURCE_CAP"})
    (output/"summary.json").write_text(encode(summary),encoding="utf-8")
    print(json.dumps({k:v for k,v in summary.items() if k not in ("cases","preregistered_file_sha256")},sort_keys=True))
    return 0 if summary["status"]=="PASS" else 1

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--runtime",type=Path,required=True)
    parser.add_argument("--registration-commit")
    parser.add_argument("--worker",action="store_true")
    parser.add_argument("--scenario")
    parser.add_argument("--cells",type=int)
    args=parser.parse_args()
    raise SystemExit(worker(args) if args.worker else supervisor(args))
