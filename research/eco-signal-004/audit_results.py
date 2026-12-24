"""Independent accounting from aggregate contributions without raw files."""
import json
from pathlib import Path
from math import isclose

doc = json.loads(Path("paired-results.json").read_text())
for part in ["train","cal","test"]:
    rows = doc[part]
    print(part,len(rows),len(set(r["group"] for r in rows)),round(sum(r["seconds"] for r in rows),4))
assert len({r["sha256"][0] for s in ("train","cal","test") for r in doc[s]})==55
print("threshold",doc["threshold"])
for label,results in doc["results"].items():
    items = [r for r in doc["test"] if label=="test" or r["kind"]!="dog"]
    seconds = sum(r["seconds"] for r in items)
    n = sum(r["ref"] for r in items)
    print(label,"n,ref_s,seconds",n,sum(r["ref_s"] for r in items),seconds)
    for method,x in results.items():
        tp=fp=fn=0
        for r in items:
            emitted = r["gates"][method]==1
            correct = r["tp"] if emitted else 0
            tp += correct
            fp += (r["proposed"] if emitted else 0)-correct
            fn += r["ref"]-correct
        assert (tp,fp,fn)==(x["tp"],x["fp"],x["fn"])
        assert isclose(fp*3600/seconds,x["fp_hour"])
        if n:
            assert isclose(2*tp/(2*tp+fp+fn),x["event_f1"])
        print(method, tp,fp,fn, *(round(x[k],5) if x[k]!=None else "-" for k in
            ("precision","recall","event_f1","fp_hour","mean_iou","onset_mae","offset_mae","duration_bias_s","coverage","exposure_coverage")),
            "interval",*[round(v,3) for v in x["rate_interval"]])
        if n:
            print("gate",x["gate"],"file F1",x["file_with_event"]["macro_F1"])
print("PASS aggregate reconciliation")
