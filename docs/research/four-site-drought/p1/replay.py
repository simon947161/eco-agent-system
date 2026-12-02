"""Replay P1 against hash-pinned open inputs and the unchanged P0 snapshot."""
import argparse
import gzip
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from statistics import mean, median

import numpy as np
from acquire_silo import ROOT, SITES
from remote import RAW, digest
from vegetation import weekly
from hydrology import GAUGES, ALT
from events import hours, flow, evaluate, match, rain_day, snow_depths
from raster_adapter import inspect

sys.path.insert(0,str(ROOT.parent))
import diagnose

END=date(2026,11,25)
DAY=timedelta(days=1)
PAIR={"daily_rain":("rain","mm"),"max_temp":("tmax","Celsius"),"radiation":("radiation","MJ/m2"),
      "et_short_crop":("et0","mm"),"vp_deficit":("vpd","hPa")}
P0=ROOT.parent/"runs"/"2026-12-02"/"input.json.gz"


def read(path):
    data=path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix==".gz" else data)


def unpack(records):
    out={s:{} for s in SITES}
    for rec in records:
        meta=rec["native"];packed=np.asarray(rec["packed"],dtype=meta["dtype"])
        if digest(packed.tobytes())!=rec["packed_sha256"] or rec["sites"]!=list(SITES):raise ValueError("packed source identity")
        if len(set(rec["dates"]))!=len(rec["dates"]) or packed.shape!=(len(rec["dates"]),len(SITES)):raise ValueError("date/point dimensions")
        for day,values in zip(rec["dates"],packed):
            for name,v in zip(SITES,values):
                dest=out[name].setdefault(rec["variable"],{})
                if day in dest:raise ValueError("duplicate source row")
                n=int(v)
                if n==meta["_FillValue"]:dest[day]=None
                else:
                    if not meta["valid_min"]<=n<=meta["valid_max"]:raise ValueError("invalid native range")
                    dest[day]=round(n*meta["scale_factor"]+meta["add_offset"],5)
    return out


def compare(a,b):
    pairs=[(x,y) for x,y in zip(a,b) if x is not None and y is not None]
    if len(a)!=len(b):raise ValueError("unequal calendars")
    return {"expected":len(a),"silo_n":sum(v is not None for v in a),"era_n":sum(v is not None for v in b),"paired":len(pairs),
            "mean_silo_minus_era":round(mean(x-y for x,y in pairs),3) if pairs else None,
            "mae":round(mean(abs(x-y) for x,y in pairs),3) if pairs else None,
            "silo_sum":round(sum(a),2) if None not in a else None,"era_sum":round(sum(b),2) if None not in b else None}


def months_back(y,m,n):
    i=y*12+m-1
    return [f"{k//12:04d}-{k%12+1:02d}" for k in range(i-n+1,i+1)]


def complete_total(series,labels):
    vals=[series.get(k) for k in labels]
    return round(sum(vals),2) if None not in vals else None


def rank_sample(value,values):
    ref=[v for v in values if v is not None]
    return dict(value_mm=value,reference_n=len(ref),ref_median_mm=round(median(ref),2) if ref else None,
                midrank_pct=round(100*(sum(v<value for v in ref)+0.5*ref.count(value))/len(ref),2) if value is not None and ref else None)


def period_days(end,n):
    return [end-i*DAY for i in reversed(range(n))]


def confirmed(ranks, enter, leave, count):
    active=False; lows=highs=0
    for p in ranks:
        lows=lows+1 if p<=enter else 0
        highs=highs+1 if p>leave else 0
        if lows>=count:active=True
        if highs>=count:active=False
    return {"active":active,"setting_in":bool(lows and not active)}


def monthly_rule(series,m):
    # Refit reference through each reporting date. Never use November for October.
    labels=months_back(2026,m,(2026-1889)*12+m)
    if any(series.get(k) is None for k in labels):return {"status":"incomplete"}
    raw=np.array([round(10*series[k]) for k in labels],dtype="int64")
    cumulative=np.r_[0,np.cumsum(raw)]
    output={}
    for name,width,enter,leave,count in [("drought",30,10,25,3),("seasonal",12,15,20,2)]:
        totals=cumulative[width:]-cumulative[:-width]; ordered=np.sort(totals)
        ranks=100*np.searchsorted(ordered,totals,side="right")/len(totals)
        left=100*np.searchsorted(ordered,totals,side="left")/len(totals)
        output[name]=dict(**confirmed(ranks,enter,leave,count),total_mm=float(totals[-1])/10,
                          windows=len(totals),pct=round(float(ranks[-1]),3),
                          strict_lower_ties_active=confirmed(left,enter,leave,count)["active"])
    return output


def site_result(name,data,era,hour,gauge,land_snow):
    result={"available":{},"windows":{},"antecedent":{}}
    for var,series in data.items():
        if var!="monthly_rain":
            result["available"][var]=sum(series.get(str(d)) is not None for d in period_days(END,84))
    for length in (84,28):
        days=period_days(END,length); stats={}
        for var,(field,unit) in PAIR.items():
            a=[data[var].get(str(d)) for d in days]; b=[era[d][field] for d in days]
            if field=="vpd":a=[v/10 if v is not None else None for v in a]
            stats[var]=compare(a,b)
            if field in ("tmax","vpd"):
                stats[var].pop("silo_sum");stats[var].pop("era_sum")
        for offset in (10,11):
            stats[f"rain_to_09_UTCplus{offset}"]=compare([data["daily_rain"].get(str(d)) for d in days],
                                                         [rain_day(hour,d,offset) for d in days])
        baseline={}
        for var in ("daily_rain","et_short_crop"):
            current=complete_total(data[var],map(str,days))
            ref=[complete_total(data[var],map(str,period_days(END.replace(year=y),length))) for y in range(2016,2026)]
            baseline[var]=rank_sample(current,ref)
        stats["same_season"]=baseline
        result["windows"][str(length)]=stats
    for m in (10,11):
        rain=data["monthly_rain"]
        value=complete_total(rain,months_back(2026,m,30))
        refs=[complete_total(rain,months_back(y,m,30)) for y in range(1991,2021)]
        result["antecedent"][f"2026-{m}"]=rank_sample(value,refs)
        result["antecedent"][f"2026-{m}"]["full_history_rule"]=monthly_rule(rain,m)
    events=evaluate(hour,era,gauge,land_snow)
    result.update(events=events,pairs=match(events))
    return result


def verify(manifest):
    for rel,expected in manifest.items():
        path=ROOT/rel
        if digest(path.read_bytes())!=expected:raise ValueError(f"frozen input changed: {rel}")


def replay():
    verify(read(ROOT/"inputs.sha256.json"))
    p0=read(P0); era=diagnose.parse(p0)
    if diagnose.shared_cutoff(era,date.fromisoformat(p0["as_of"]))!=END:raise ValueError("P0 cutoff differs")
    records=read(RAW/"silo.json.gz")+read(RAW/"silo-seasonal.json.gz")+read(RAW/"silo-history.json.gz")
    for r in records:
        if r["variable"] in PAIR and r["native"]["units"]!=PAIR[r["variable"]][1]:raise ValueError("SILO unit mismatch")
    data=unpack(records); hourly=read(RAW/"hourly.json.gz"); snow=read(RAW/"snow.json.gz")
    tile=inspect(RAW/"202611.monthly_rain.tif",read(RAW/"tile.json"),SITES)
    result={}
    for n in SITES:
        if not math.isclose(tile[n],data[n]["monthly_rain"]["2026-11"],abs_tol=.051):raise ValueError("SILO TIFF and NetCDF disagree")
        gauge=flow(RAW/f"gauge-{GAUGES[n]}.xml.gz")
        hourly_site=hours(hourly[n]); land_snow=snow_depths(snow[n])
        result[n]=site_result(n,data[n],era[n],hourly_site,gauge,land_snow)
        if n in ALT:
            alt=flow(RAW/f"gauge-{ALT[n]}.xml.gz")
            result[n]["alternate_gauge"]={"station":ALT[n],"pairs":match(evaluate(hourly_site,era[n],alt,land_snow))}
    return dict(cutoff=str(END),tile_november_mm=tile,sites=result,weekly=weekly(read(RAW/"viirs.json.gz")))


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True)
    args=p.parse_args();args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_bytes((json.dumps(replay(),indent=2,allow_nan=False)+"\n").encode("utf-8"))
