"""Maintain the measured-station ledger independently from the two gridded daily feeds."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
import importlib
import json
import math
from pathlib import Path
import tempfile

PROVIDERS = ("rain","hydro","snow")
METRICS = {"rain","flow","snow_depth"}


def timestamp(value):
    if len(value)==10:
        return date.fromisoformat(value).isoformat()
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.utcoffset() is None:
        raise ValueError("subdaily measurement lacks UTC offset")
    return parsed.astimezone(timezone.utc).isoformat()


def station_check(station, now):
    if not station["name"] or not station["id"] or not station["provider"] or not station["url"].startswith("https://"):
        raise ValueError("station identity or provenance missing")
    if not (-38.5 < station["lat"] < -34 and 146 < station["lon"] < 151):
        raise ValueError("station outside study bounds")
    metrics=set()
    for series in station["series"]:
        key=series["metric"]
        if key not in METRICS or key in metrics or not series["unit"] or not series["sourceUrl"].startswith("https://"):
            raise ValueError("unsupported series or missing units/source")
        metrics.add(key)
        times=set()
        for r in series["records"]:
            stamp=timestamp(r["time"])
            last_date=(now.astimezone(timezone.utc)+timedelta(hours=11)).date().isoformat()
            if stamp in times or r["time"][:10]>last_date:
                raise ValueError("duplicate/future time")
            times.add(stamp)
            value=r["value"]
            if value is not None and (type(value) not in (float,int) or not math.isfinite(value) or (key!="flow" and value<0)):
                raise ValueError("invalid observation")
            if "quality" not in r:
                raise ValueError("native quality field absent")
        series["records"].sort(key=lambda r:timestamp(r["time"]))
    if not metrics:
        raise ValueError("empty station")


def build(now, previous, collectors):
    prior={s["id"]:s for s in (previous or {}).get("stations",[])}
    def run(item):
        key,fn=item
        try:
            data=fn(now)
            if key=="hydro":
                from park_hydro import verify
                verify(data)
            stations=data.pop("stations")
            seen=set()
            for s in stations:
                s["id"]=str(s["id"])
                if s["id"] in seen:
                    raise ValueError("duplicate gauge ID")
                seen.add(s["id"])
                if s["series"]:
                    station_check(s,now)
            return key,stations,data
        except Exception as exc:
            return key,[],dict(status="source_unavailable",error=str(exc)[:400],gaps=[])
    output,providers={},{}
    with ThreadPoolExecutor(max_workers=len(collectors)) as pool:
        for key,stations,meta in pool.map(run,collectors.items()):
            providers[key]=meta
            for s in stations:
                if s["id"] in output:
                    raise ValueError("cross-provider station ID collision: "+s["id"])
                old=prior.get(s["id"])
                if not s["series"]:
                    if old:
                        output[s["id"]]=dict(old,retained=True)
                    continue
                for i,q in enumerate(s["series"]):
                    if q.get("status")=="unavailable" and old:
                        prior_series=next((v for v in old["series"] if v["metric"]==q["metric"]),None)
                        if prior_series:
                            s["series"][i]=dict(prior_series,retained=True,refreshError=q.get("error"))
                if any(r["value"] is not None for q in s["series"] for r in q["records"]):
                    output[s["id"]]=dict(s,collection=key)
            failed_rain={g.get("id") for g in meta.get("gaps",[]) if isinstance(g,dict) and "读取或核验失败" in g.get("reason","")}
            for sid in failed_rain:
                if sid in prior and sid not in output:
                    output[sid]=dict(prior[sid],retained=True)
            if meta.get("status") in {"source_unavailable","unavailable","error","partial","partial_failure","retained"} or meta.get("error") or meta.get("errors"):
                for old in prior.values():
                    if old["collection"]==key and old["id"] not in output:
                        output[old["id"]]=dict(old,retained=True)
    counts={}
    for s in output.values():
        for series in s["series"]:
            k=series["metric"]
            counts[k]=counts.get(k,0)+sum(r["value"] is not None for r in series["records"])
    return dict(schema=1,checkedAt=now.isoformat(),providers=providers,stations=list(output.values()),
                counts=counts,stationCount=len(output),seriesCount=sum(len(s["series"]) for s in output.values()))


def check(batch):
    now=datetime.fromisoformat(batch["checkedAt"])
    ids=set()
    for s in batch["stations"]:
        station_check(s,now)
        if s["id"] in ids or s["collection"] not in batch["providers"]:
            raise ValueError("duplicate station or missing provider receipt")
        ids.add(s["id"])
        if s["id"]=="TERN:AU-Sno":
            from park_snow import archived_rain
            if s["series"]!=archived_rain()["series"] or not s.get("archiveOnly"):
                raise ValueError("TERN archive replay mismatch")
        for q in s["series"]:
            if s["collection"]=="hydro" and q.get("status") in ("ok","no_valid_records"):
                from park_hydro import decode, unpack
                if decode(unpack(q["raw"]),s["id"],q["metric"],now)!=q["records"]:
                    raise ValueError("WaterML replay mismatch")
            if s["collection"]=="rain":
                for r in q["records"]:
                    if not r.get("rawRainField") and r["value"] is None:
                        continue
                    native=r["rawRainField"]
                    code=int(native[6:])
                    if r["sourceCode"]!=code or r["value"]!=(float(native[:6]) if code==0 else None):
                        raise ValueError("station rain code/value mismatch")
    counts={}
    for s in batch["stations"]:
        for item in s["series"]:
            counts[item["metric"]]=counts.get(item["metric"],0)+sum(r["value"] is not None for r in item["records"])
    if counts!=batch["counts"] or len(ids)!=batch["stationCount"] or sum(len(s["series"]) for s in batch["stations"])!=batch["seriesCount"]:
        raise ValueError("observation totals mismatch")
    if set(batch["providers"])!=set(PROVIDERS):
        raise ValueError("missing source audit")
    return batch


if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output",type=Path,help="public observations JSON")
    ap.add_argument("--verify",action="store_true")
    args=ap.parse_args()
    prior=json.loads(args.output.read_bytes()) if args.output.exists() else None
    if args.verify:
        data=check(prior)
    else:
        collectors={p:importlib.import_module("park_"+p).collect for p in PROVIDERS}
        data=check(build(datetime.now(timezone.utc),prior,collectors))
        with tempfile.NamedTemporaryFile(dir=args.output.parent,delete=False) as f:
            f.write((json.dumps(data,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n").encode())
        Path(f.name).replace(args.output)
    print(data["checkedAt"],data["stationCount"],"stations",data["seriesCount"],"series",data["counts"])
    print({k:v.get("status","checked") for k,v in data["providers"].items()})
