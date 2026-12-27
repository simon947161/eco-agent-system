"""Read-only public audit. --local additionally requires the private, sealed Windows ledger."""
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
LOCAL=ROOT/"local"
RUN="GPU01-283-24-R3-20261226T2330Z"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def demand(ok,msg):
    if not ok:
        raise ValueError(msg)


def sources(folder,files):
    return {f:sha((folder/f).read_bytes().replace(b"\r\n",b"\n")) for f in files}


def evidence():
    m=json.loads((ROOT/"R3_SEALED.json").read_bytes())
    demand(m["status"]=="SEALED" and m["run"]==RUN,"run")
    demand(m["source_lf_sha256"]==sources(ROOT,m["source_lf_sha256"]),"source")
    names=[f"f{i:04}" for i in range(240)]
    items=m["nodes"]
    demand(set(items)==set(names+["preflight","scene","benchmark","encode","decode","receipt"]),"node count")
    for k,item in items.items():
        demand(len(bytes.fromhex(item["digest"]))==32 and item["status"]=="VALIDATED" and
               item["attempts"]==(2 if k in ("f0030","f0238") else 1),"node "+k)
    demand(len({items[k]["digest"] for k in names})==240,"frames")
    rec=m["receipt"]
    demand(rec["run"]==RUN and rec["state"]=="VALIDATED" and rec["frames"]==240
           and rec["seconds"]==10 and rec["fps"]==24 and rec["cost"]==0,"receipt")
    demand(items["receipt"]["digest"]==sha(json.dumps(rec,sort_keys=True,indent=2).encode()),"receipt digest")
    demand(rec["sha256"]==items["encode"]["digest"]==m["ack"]["sha256"]==m["unpaced"]["sha"]
           and rec["scene"]==items["scene"]["digest"],"artifacts")
    demand(m["ack"]==dict(run=RUN,mission=rec["mission"],revision=rec["revision"],sha256=rec["sha256"]),"brain")
    d=m["stability"]
    demand(d["seconds"]>=14400 and d["checks"]>=1441 and d["max_gap"]<30 and d["state"]=="VALIDATED","stability")
    demand(m["gpu"]["seconds"]>=1800 and m["gpu"]["max_gap"]<15,"sweep")
    demand(all(m["unpaced"][k]==240 for k in ["decoded","dimensions","timestamps","distinct"]),"unpaced")
    print("PASS public metadata and normalized source bytes",len(m["source_lf_sha256"]),len(items),"nodes")
    return m


def local(m):
    from export_r3 import collect
    demand(collect()==m,"local evidence differs")
    print("PASS local sealed ledger, source maps, media, UI receipts and all frame hashes")


if __name__=="__main__":
    meta=evidence()
    if sys.argv[1:]==["--local"]:
        local(meta)
    else:
        print("No local media or devices examined")
