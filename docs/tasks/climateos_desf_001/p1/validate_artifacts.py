"""Validate the published P1 package without a physical rerun."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import time
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parent
EXCLUDE={"evidence/manifest.json","evidence/package_validation.json"}
def check(ok,message):
    if not ok:raise AssertionError(message)
def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
def run(write=False):
    cpu=time.process_time()
    files={}
    raw_run_bytes=0
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:continue
        rel=path.relative_to(ROOT).as_posix()
        if rel.startswith("evidence/run/"):
            raw_run_bytes+=path.stat().st_size
            continue
        if rel in EXCLUDE:continue
        data=path.read_bytes()
        if path.suffix!=".zip":data.decode("utf-8")
        if path.suffix==".json":json.loads(data)
        files[rel]={"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
                    "git_blob":hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()}
    local_links=0
    for path in ROOT.glob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)",path.read_text(encoding="utf-8")):
            if target.startswith(("https://","http://","#")):continue
            dest=(path.parent/unquote(target.split("#")[0])).resolve()
            check(dest.is_relative_to(ROOT),"Escaping local link")
            rel=dest.relative_to(ROOT).as_posix()
            check(dest.exists() or (write and rel in EXCLUDE),"Broken link:"+target)
            local_links+=1
    reg=json.loads((ROOT/"evidence/registration.json").read_bytes())
    summary=json.loads((ROOT/"evidence/run_summary.json").read_bytes())
    metrics=json.loads((ROOT/"evidence/metrics.json").read_bytes())
    check(dt.datetime.fromisoformat(reg["commit_created_utc"].replace("Z","+00:00"))<
          dt.datetime.fromisoformat(summary["started_utc"]),"Registration not before run")
    check(reg["registration_commit"]==summary["preregistration_commit"],"Registration pin")
    for p in reg["registered_files"]:
        name=p["path"].split("/p1/",1)[1]
        check(files[name]["git_blob"]==p["git_blob"],"Preregistered source changed")
    check(files["evidence/run_logs.zip"]["sha256"]==metrics["run_archive_sha256"],"Archive hash")
    check(metrics["worker_cases"]==36 and metrics["status"]==summary["status"]=="PASS","Result status")
    check(summary["reruns"]==0 and not summary["failures"] and metrics["science"]=="PENDING","Science gate")
    check(metrics["targeted_controls"]==51 and metrics["intentional_fault_attempts"]==9,"Control totals")
    check(summary["total_cpu_s"]<600 and summary["combined_peak_working_set_upper_bound_bytes"]<1024**3,"Resource cap")
    manifest={"scope":"P1_PUBLISHED_FILE_BYTES","files":files,
              "excluded_self_references":sorted(EXCLUDE),
              "local_uncompressed_run":"Excluded from publication; original streams preserved in evidence/run_logs.zip"}
    manifest_bytes=encoded(manifest)
    if write:review_cpu=time.process_time()-cpu
    else:review_cpu=json.loads((ROOT/"evidence/package_validation.json").read_bytes())["write_validation_cpu_s"]
    report={"status":"PASS","scope":"ARTIFACT_CHECKS_ONLY_NO_MODEL_EXECUTION",
            "published_files":len(files)+2,"manifested_nonself_files":len(files),"relative_file_links":local_links,
            "registration_blobs_unchanged":len(reg["registered_files"]),"registered_worker_cases":36,
            "negative_contract_controls":51,"rollback_attempts":9,"physical_model_runs_this_check":0,
            "science":"PENDING","manifest_sha256":hashlib.sha256(manifest_bytes).hexdigest(),
            "write_validation_cpu_s":review_cpu,
            "published_bytes":0,"local_uncompressed_run_bytes":raw_run_bytes,"local_footprint_bytes":0,
            "output_cap_bytes":25*1024*1024}
    # Fixed point only for decimal byte-count fields, not a numerical experiment.
    for _ in range(10):
        count=sum(x["bytes"] for x in files.values())+len(manifest_bytes)+len(encoded(report))
        if count==report["published_bytes"] and count+raw_run_bytes==report["local_footprint_bytes"]:break
        report["published_bytes"]=count;report["local_footprint_bytes"]=count+raw_run_bytes
    check(report["local_footprint_bytes"]<25*1024*1024,"Final output cap")
    if write:
        (ROOT/"evidence/manifest.json").write_bytes(manifest_bytes)
        (ROOT/"evidence/package_validation.json").write_bytes(encoded(report))
    else:
        check((ROOT/"evidence/manifest.json").read_bytes()==manifest_bytes,"Manifest mismatch")
        # A checkout normally has no local uncompressed run; its presence is not a published invariant.
        old=json.loads((ROOT/"evidence/package_validation.json").read_bytes())
        for key in ("local_uncompressed_run_bytes","local_footprint_bytes","published_bytes"):
            report[key]=old[key]
        check(old==report,"Package result mismatch")
        check(sum(x["bytes"] for x in files.values())+len(manifest_bytes)+len((ROOT/"evidence/package_validation.json").read_bytes())==old["published_bytes"],"Publication bytes")
    print(json.dumps({**report,"current_check_cpu_s":time.process_time()-cpu},sort_keys=True))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--write",action="store_true")
    run(p.parse_args().write)
