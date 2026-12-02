"""Extract original packed SILO values, coordinates, units and version metadata."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
import sys

import h5py
import numpy as np

from remote import ROOT, RAW, RangeFile, save_json, digest

sys.path.insert(0, str(ROOT.parent))
from diagnose import SITES

S3 = "https://silo-open-data.s3.ap-southeast-2.amazonaws.com/Official/annual"
VARIABLES = ("daily_rain", "max_temp", "min_temp", "vp", "vp_deficit", "rh_tmax", "rh_tmin",
             "radiation", "et_short_crop", "et_morton_actual")
FIRST, LAST = date(2026, 8, 27), date(2026, 11, 30)


def attr(v, name):
    val = v.attrs.get(name)
    if val is None:
        return None
    if isinstance(val, bytes):
        return val.decode()
    return np.asarray(val).item()


def extract(job, single_day=None):
    variable, year = job
    url = f"{S3}/{variable}/{year}.{variable}.nc"
    dates, packed = [], []
    limits={"budget":200_000,"request_cap":15} if single_day else {}
    with RangeFile(url,**limits) as src, h5py.File(src, "r") as f:
        v, t = f[variable], f["time"]
        lats, lons = f["lat"][:], f["lon"][:]
        if not (np.allclose(np.diff(lats), .05) and np.allclose(np.diff(lons), .05)):
            raise ValueError("grid changed")
        ix = [(int(np.abs(lats-y).argmin()), int(np.abs(lons-x).argmin())) for y,x in SITES.values()]
        coords = {name: [round(float(lats[r]),4),round(float(lons[c]),4)] for name,(r,c) in zip(SITES,ix)}
        if v.chunks != (1,len(lats),len(lons)) or v.id.get_create_plist().get_nfilters():
            raise ValueError(f"review native chunk layout: {variable}")
        origin = date.fromisoformat(attr(t, "units").split("since ")[-1].strip())
        for i, offset in enumerate(t[:]):
            day = origin + timedelta(days=float(offset))
            if single_day and day!=single_day:
                continue
            if variable == "monthly_rain":
                if (day.year, day.month) > (2026,11):
                    continue
            else:
                first, last = (FIRST, LAST) if year == 2026 else (date(year,9,3),date(year,11,25))
                if not first <= day <= last:
                    continue
            elem = v.dtype.itemsize
            cells = [r*len(lons)+c for r,c in ix]
            begin, end = min(cells), max(cells)
            base = v.id.get_chunk_info_by_coord((i,0,0))
            if base.size != len(lats)*len(lons)*elem:
                raise ValueError("unexpected packed layer")
            block = src.part(base.byte_offset+begin*elem, (end-begin+1)*elem)
            values = np.frombuffer(block, dtype=v.dtype)
            packed.append([int(values[k-begin]) for k in cells])
            dates.append(day.strftime("%Y-%m") if variable == "monthly_rain" else day.isoformat())
        if not dates or len(dates) != len(set(dates)):
            raise ValueError(f"unexpected time labels {job}")
        meta = {k: attr(v,k) for k in ("units","long_name","scale_factor","add_offset","_FillValue","valid_min","valid_max")}
        meta.update(dtype=v.dtype.str, dimensions=list(v.shape), time_units=attr(t,"units"),
                    grid_keys=list(f.keys()), crs={k:str(val) for k,val in f["crs"].attrs.items() if k in ("grid_mapping_name","spatial_ref","crs_wkt")})
        return dict(variable=variable, year=year, sites=list(SITES), centres=coords, native=meta,
                    dates=dates, packed=packed, packed_sha256=digest(np.asarray(packed,dtype=v.dtype).tobytes()),
                    source=src.receipt())


if __name__ == "__main__":
    from pathlib import Path
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--seasonal",action="store_true",help="2016–2025 same-ending 84/28-day rainfall and reference ET")
    p.add_argument("--history",action="store_true",help="complement frozen 1988+ monthly history with 1889–1987")
    p.add_argument("--one-day",type=date.fromisoformat,help="cost audit for one completed day in the 2026 pilot")
    args=p.parse_args()
    jobs = [(v,2026) for v in VARIABLES] + [("monthly_rain",y) for y in range(1988,2027)]
    if args.seasonal:
        jobs = [(v,y) for y in range(2016,2026) for v in ("daily_rain","et_short_crop")]
    if args.history:
        if args.seasonal or args.one_day:p.error("choose one extraction scope")
        jobs=[("monthly_rain",year) for year in range(1889,1988)]
    from functools import partial
    from time import monotonic
    t0=monotonic()
    if args.one_day:
        if args.seasonal or not FIRST<=args.one_day<=LAST:p.error("daily benchmark outside the bounded pilot")
        jobs=[(v,2026) for v in VARIABLES]
    with ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(partial(extract,single_day=args.one_day),jobs))
    if args.one_day:
        save_json(args.out/"daily-cost.json",dict(day=str(args.one_day),wall_seconds=round(monotonic()-t0,2),
                  range_requests=sum(r["source"]["requested_ranges"] for r in records),
                  transferred_bytes=sum(r["source"]["transferred_bytes"] for r in records),
                  records=[dict(variable=r["variable"],source=r["source"],packed=r["packed"],sites=r["sites"]) for r in records]))
    else:
        name="silo-history.json.gz" if args.history else ("silo-seasonal.json.gz" if args.seasonal else "silo.json.gz")
        save_json(args.out/name, records)
    print("files",len(records),"bytes",sum(x["source"]["transferred_bytes"] for x in records))
