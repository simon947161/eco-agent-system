"""Descriptive, within-site matched rain events. All clocks are explicit."""
from datetime import date, datetime, time, timedelta, timezone
from itertools import combinations
from math import log
from statistics import mean
from xml.etree import ElementTree as ET
import gzip
import json

from remote import digest

HOUR=timedelta(hours=1)
DAY=timedelta(days=1)
UTC=timezone.utc
GAUGE_TIME=timezone(timedelta(hours=10))
XLINK="{http://www.w3.org/1999/xlink}title"


def flow(path):
    root=ET.fromstring(gzip.decompress(path.read_bytes()))
    series=root.findall(".//{*}MeasurementTimeseries")
    if len(series)!=1 or series[0].find(".//{*}uom").get("code")!="cumec":
        raise ValueError("expected one m3/s series")
    default=series[0].find(".//{*}defaultPointMetadata//{*}qualifier").get(XLINK)
    rows={}
    for point in series[0].findall(".//{*}MeasurementTVP"):
        stamp=datetime.fromisoformat(point.findtext("{*}time"))
        if stamp.utcoffset()!=timedelta(hours=10) or stamp.hour!=0:raise ValueError("unexpected gauge day")
        q=point.find(".//{*}qualifier")
        code=q.get(XLINK) if q is not None else default
        value=point.findtext("{*}value")
        if stamp.date() in rows:raise ValueError("duplicate gauge day")
        # Only codes actually inspected for this pilot; 140 retained as lower-quality evidence.
        rows[stamp.date()]=(float(value) if code in {"10","140"} and value and float(value)>=0 else None,code)
    return rows


def hours(entry):
    if "payload" not in entry:return {}
    b=entry["payload"]
    if digest(b.encode())!=entry["source"]["sha256"]:raise ValueError("hourly hash mismatch")
    j=json.loads(b); h=j["hourly"]
    expected={"time":"iso8601","precipitation":"mm","snowfall":"cm","snow_depth":"m","temperature_2m":"°C"}
    if j["hourly_units"]!=expected or j["utc_offset_seconds"]!=0:raise ValueError("hourly units/calendar")
    keys=[k for k in expected if k!="time"]
    if any(len(h[k])!=len(h["time"]) for k in keys):raise ValueError("hour count")
    times=[datetime.fromisoformat(t).replace(tzinfo=UTC) for t in h["time"]]
    if any(b-a!=HOUR for a,b in zip(times,times[1:])):raise ValueError("hour gap")
    return {t:{k:h[k][i] for k in keys} for i,t in enumerate(times)}


def rain_day(rows,day,utc_offset):
    end=datetime.combine(day,time(9),timezone(timedelta(hours=utc_offset))).astimezone(UTC)
    values=[rows.get(end-i*HOUR,{}).get("precipitation") for i in range(24)]
    return sum(values) if None not in values else None


def spells(weather):
    rainy=[t for t,r in weather.items() if r["precipitation"] is not None and r["precipitation"]>=0.2]
    groups=[]
    for t in rainy:
        if not groups or t-groups[-1][-1]>12*HOUR:groups.append([])
        groups[-1].append(t)
    return groups


def snow_depths(entry):
    if "payload" not in entry:return {}
    raw=entry["payload"]
    if digest(raw.encode())!=entry["source"]["sha256"]:raise ValueError("ERA5-Land hash mismatch")
    j=json.loads(raw)
    if j["hourly_units"].get("snow_depth")!="m" or j["utc_offset_seconds"]!=0:raise ValueError("snow units/calendar")
    return {datetime.fromisoformat(t).replace(tzinfo=UTC):v for t,v in zip(j["hourly"]["time"],j["hourly"]["snow_depth"],strict=True)}


def evaluate(weather,soil,gauge,land_snow):
    events=[]
    for group in spells(weather):
        start,end=group[0],group[-1]
        if start.date()<date(2026,9,3) or end.date()>date(2026,11,25):continue
        duration=int((end-start)/HOUR)+1
        around=[weather.get(start+i*HOUR,{}) for i in range(-12,duration+12)]
        if any(r.get("precipitation") is None for r in around):continue
        segment=around[12:12+duration]; total=sum(r["precipitation"] for r in segment)
        if total<5:continue
        pre=soil.get(start.date()-DAY,{}).get("soil")
        qbase=start.astimezone(GAUGE_TIME).date()-DAY
        qend=end.astimezone(GAUGE_TIME).date()
        qdays=[qend+i*DAY for i in range(3)]
        q=[gauge.get(d,(None,None)) for d in [qbase,*qdays]]
        snow=around[:12+duration]
        melt=None
        depths=[land_snow.get(start+i*HOUR) for i in range(-12,duration)]
        if None not in depths and all(all(r.get(k) is not None for k in ("snowfall","temperature_2m")) for r in snow):
            melt=any(r["snowfall"]>0 for r in snow) or any(a-b>.002 and r["temperature_2m"]>0 for a,b,r in zip(depths,depths[1:],snow[1:]))
        response=lag=None
        if all(x[0] is not None for x in q):
            peak=max(x[0] for x in q[1:]);lag=next(i for i,x in enumerate(q[1:]) if x[0]==peak)
            response=round(peak-q[0][0],3)
        events.append(dict(start=start.isoformat(),end=end.isoformat(),total_mm=round(total,2),duration_h=duration,
                           peak_mm_h=max(r["precipitation"] for r in segment),root_before=pre,snow_signal=melt,
                           q_codes=sorted(set(x[1] for x in q if x[1])),q_baseline_date=str(qbase),
                           q_response_end=str(qdays[-1]),q_delta_m3s=response,peak_lag_days=lag))
    # Retain overlapping/unmatched events in the audit; tag contaminated response intervals.
    for event in events:
        event["other_rain_in_response"]=any(
            x["start"]>event["end"] and datetime.fromisoformat(x["start"]).astimezone(GAUGE_TIME).date()<=date.fromisoformat(event["q_response_end"])
            for x in events)
    return events


def match(events):
    candidates=[]
    for i,j in combinations(range(len(events)),2):
        a,b=events[i],events[j]
        if any(e[k] is None for e in (a,b) for k in ("root_before","q_delta_m3s","snow_signal")):continue
        if a["snow_signal"]!=b["snow_signal"] or a["q_response_end"]>=b["q_baseline_date"]:continue
        if (date.fromisoformat(b["start"][:10])-date.fromisoformat(a["start"][:10])).days>60:continue
        ratios=[abs(log(a[k]/b[k])) for k in ("total_mm","duration_h","peak_mm_h")]
        if any(r>log(limit) for r,limit in zip(ratios,(1.5,2,2))):continue
        if abs(a["root_before"]-b["root_before"])<.01:continue
        candidates.append((sum(ratios),i,j))
    used=set(); pairs=[]
    for _,i,j in sorted(candidates):
        if i in used or j in used:continue
        used.update([i,j])
        dry,wet=sorted((events[i],events[j]),key=lambda a:a["root_before"])
        pairs.append(dict(drier=dry["start"],wetter=wet["start"],wet_minus_dry_q_m3s=round(wet["q_delta_m3s"]-dry["q_delta_m3s"],3),
                          lags_days=[dry["peak_lag_days"],wet["peak_lag_days"]],
                          other_rain=any(e["other_rain_in_response"] for e in (dry,wet)),
                          only_code_10=all(e["q_codes"]==["10"] for e in (dry,wet))))
    return pairs
