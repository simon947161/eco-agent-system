"""Offline evidence review/packing. Does not import or run any model."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import time
import zipfile

ROOT=Path(__file__).resolve().parent
def check(ok,message):
    if not ok:raise AssertionError(message)
def dump(obj):
    return json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+"\n"

def review(pack=False,write=False):
    start=time.process_time()
    archive=ROOT/"evidence/run_logs.zip"
    if pack:
        check(not archive.exists(),"Archive already exists; never overwrite raw evidence")
        with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for path in sorted((ROOT/"evidence/run").iterdir()):
                if path.is_file():
                    info=zipfile.ZipInfo(path.name,date_time=(1980,1,1,0,0,0))
                    info.compress_type=zipfile.ZIP_DEFLATED
                    z.writestr(info,path.read_bytes())
    with zipfile.ZipFile(archive) as z:
        check(z.testzip() is None,"Archive CRC")
        raw={name:z.read(name) for name in z.namelist()}
    proto=json.loads((ROOT/"protocol.json").read_bytes())
    snapshot=json.loads(raw["execution_start.json"])
    summary=json.loads(raw["summary.json"])
    expected=[s["id"]+"_n"+str(n) for s in proto["scenarios"] for n in proto["resolutions"]]
    names=[name for name in raw if re.fullmatch(r"S[0-9]{2}_n[0-9]+[.]json",name)]
    check(sorted(names)==sorted(x+".json" for x in expected),"Exactly 36 registered worker cases")
    rows=[json.loads(raw[name+".json"]) for name in expected]
    check(summary["status"]=="PASS" and summary["reruns"]==0 and not summary["failures"],"Run status")
    check(all(r["status"]=="PASS" and r["science"]=="PENDING" and not r["real_data_admitted"] for r in rows),"Case/science status")
    check(all(raw[name+".stderr.txt"]==b"" for name in expected),"Unexpected stderr")
    for name,h in snapshot["preregistered_file_sha256"].items():
        check(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,"Changed preregistered file:"+name)
    check(snapshot["preregistered_file_sha256"]==summary["preregistered_file_sha256"],"Start/end registration")
    check(summary["total_cpu_s"]<=600 and max(x["cpu_s"] for x in summary["cases"])<=60,"CPU cap")
    check(summary["combined_peak_working_set_upper_bound_bytes"]<=1024**3,"Memory cap")
    pins=json.loads((ROOT/"runtime_sources.json").read_bytes())["git_blobs"]
    imported={}
    for row in rows:
        for path,entry in row["imported_sources"].items():
            check(pins[path]==entry["git_blob"],"Runtime source pin")
            check(path not in imported or imported[path]==entry,"Runtime changed between workers")
            imported[path]=entry
    for suffix in ("state.py","ports.py","models.py","coupling.py","graph.py"):
        check(any(p.endswith("/"+suffix) for p in imported),"Missing actual reuse:"+suffix)
    traces=[t for row in rows for t in row.get("trace",[])]
    metrics={
      "worker_cases":len(rows),"physical_steps_retained":sum(r.get("physical_steps",0) for r in rows),
      "intentional_fault_attempts":sum(r.get("physical_attempts",0) for r in rows),
      "committed_steps_then_rolled_back":sum(r.get("committed_steps_before_intentional_rollback",0) for r in rows),
      "native_port_calls_including_rejected_attempts":sum(r.get("native_port_calls",0) for r in rows),
      "targeted_controls":sum(len(r.get("controls",[])) for r in rows),
      "max_independent_water_residual_kg_m2":max(abs(v) for t in traces for v in t["independent"]["water_signed_kg_m2"]),
      "max_independent_energy_residual_J_m2":max(abs(v) for t in traces for v in t["independent"]["energy_signed_J_m2"]),
      "max_native_water_residual_kg_m2":max(t["native_water_residual_kg_m2"] for t in traces),
      "max_native_energy_residual_J_m2":max(t["native_energy_residual_J_m2"] for t in traces),
      "max_cumulative_area_mean_water_residual_kg_m2":max(abs(r.get("cumulative_water_signed_kg_m2",0)) for r in rows),
      "max_cumulative_area_mean_energy_residual_J_m2":max(abs(r.get("cumulative_energy_signed_J_m2",0)) for r in rows),
      "diffusion_convergence":summary["diffusion_convergence"],
      "max_case_cpu_s":max(x["cpu_s"] for x in summary["cases"]),
      "max_case_wall_s":max(x["wall_s"] for x in summary["cases"]),
      "total_run_cpu_s":summary["total_cpu_s"],"run_wall_s":summary["wall_s"],
      "combined_peak_working_set_upper_bound_bytes":summary["combined_peak_working_set_upper_bound_bytes"],
      "runtime_imports":imported,"run_archive_sha256":hashlib.sha256(archive.read_bytes()).hexdigest(),
      "raw_members":{name:{"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()} for name,data in sorted(raw.items())},
      "checks_by_case":{r["case"]:r.get("checks",r.get("uncertainty")) for r in rows},
      "baseline_comparisons":{r["case"]:r["baseline_comparison"] for r in rows if r.get("baseline_comparison")},
      "case_controls":{r["case"]:r["controls"] for r in rows if r.get("controls")},
      "status":"PASS","scope":"ARCHIVED_RESULT_AND_SOURCE_INTEGRITY_NO_NEW_MODEL_EXECUTION",
      "science":"PENDING","forecast_skill":None,"physical_reruns":0
    }
    check(metrics["physical_steps_retained"]==840 and metrics["intentional_fault_attempts"]==9,"Step count")
    check(metrics["targeted_controls"]==51,"Control count")
    check(metrics["max_independent_water_residual_kg_m2"]<1e-8 and metrics["max_independent_energy_residual_J_m2"]<1e-5,"Independent closure")
    check(all(x["status"]=="PASS" for r in rows for x in r.get("controls",[])),"Negative control failures")
    control_rollbacks=[v for r in rows for v in r.get("controls",[]) if "full_state_equal" in v]
    check(len(control_rollbacks)==9 and all(v["full_state_equal"] and v["state_hash_before"]==v["state_hash_after"] and v["port_clocks_before"]==v["port_clocks_after"] for v in control_rollbacks),"Rollback evidence")
    stream=io.StringIO(newline="")
    fields=["case","cells","status","physical_steps","native_port_calls","cpu_s","peak_working_set_bytes",
            "max_water_residual_kg_m2","max_energy_residual_J_m2"]
    writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
    for row,resource in zip(rows,summary["cases"]):
        check(row["case"]==resource["case"],"Case resource alignment")
        writer.writerow({**{k:row.get(k,0) for k in fields[:5]},
                         "cpu_s":resource["cpu_s"],"peak_working_set_bytes":resource["peak_working_set_bytes"],
                         "max_water_residual_kg_m2":max([t["native_water_residual_kg_m2"] for t in row.get("trace",[])]+[0.]),
                         "max_energy_residual_J_m2":max([t["native_energy_residual_J_m2"] for t in row.get("trace",[])]+[0.])})
    if write:
        (ROOT/"evidence/metrics.json").write_text(dump(metrics),encoding="utf-8")
        (ROOT/"evidence/cases.csv").write_text(stream.getvalue(),encoding="utf-8",newline="")
        # Readable exact original supervisor log; canonical per-worker streams remain in the archive.
        (ROOT/"evidence/run_summary.json").write_bytes(raw["summary.json"])
    else:
        check(json.loads((ROOT/"evidence/metrics.json").read_bytes())==metrics,"Metrics differ")
        check((ROOT/"evidence/run_summary.json").read_bytes()==raw["summary.json"],"Summary differs")
        check((ROOT/"evidence/cases.csv").read_bytes()==stream.getvalue().encode(),"CSV differs")
    print(json.dumps({"status":"PASS","worker_cases":len(rows),"targeted_controls":metrics["targeted_controls"],
                      "archive_members":len(raw),"source_files":len(imported),"physical_model_runs":0,
                      "review_cpu_s":time.process_time()-start,"mode":"pack_and_write" if pack else "verify"},sort_keys=True))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--pack",action="store_true");p.add_argument("--write",action="store_true")
    a=p.parse_args();review(a.pack,a.write)
