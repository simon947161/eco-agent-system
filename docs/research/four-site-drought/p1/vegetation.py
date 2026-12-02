"""Subset NOAA-20 VIIRS CDR v1, preserve native QA, then form explicit seven-day MVCs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from xml.etree import ElementTree as XML

import h5py
import numpy as np

from acquire_silo import SITES
from remote import RangeFile, save_json

BUCKET = "https://noaa-cdr-ndvi-pds.s3.amazonaws.com"
START = date(2026,11,9)
END = date(2026,11,22)


def get_day(job):
    day, key = job
    if key is None:
        return {"day": str(day), "status": "no NOAA-20 object in published index"}
    with RangeFile(BUCKET+"/"+key) as src, h5py.File(src) as f:
        lat,lon = f["latitude"][:],f["longitude"][:]
        ix=[(int(np.abs(lat-y).argmin()),int(np.abs(lon-x).argmin())) for y,x in SITES.values()]
        rr,cc=zip(*ix)
        v,qa=f["NDVI"],f["QA"]
        # Read region once; otherwise h5py may decompress the same large chunk four times.
        roi=v[0,min(rr):max(rr)+1,min(cc):max(cc)+1]
        flags=list(zip(qa.attrs["flag_meanings"].decode().strip("\x03 ").split(),qa.attrs["flag_masks"].tolist(),qa.attrs["flag_values"].tolist()))
        points={}
        for name,(r,c) in zip(SITES,ix):
            points[name]={"packed":int(roi[r-min(rr),c-min(cc)]),"qa":int(qa[0,r,c]) & 65535,
                          "centre":[round(float(lat[r]),4),round(float(lon[c]),4)]}
        return dict(day=str(day),status="available",points=points,flags=flags,fill=int(v.attrs["_FillValue"].item()),
                    valid=v.attrs["valid_range"].tolist(),scale=float(v.attrs["scale_factor"].item()),
                    offset=float(v.attrs["add_offset"].item()),source=src.receipt())


def decode(raw, point):
    native = point["packed"]
    flags = {name for name,mask,value in raw["flags"] if (point["qa"] & mask)==(value & 65535)}
    necessary = {"snow-ice_flag_no_snow-ice","cloud_flag_no_cloud","cloud_shadow_no","cloud_state_confident_clear",
                 "thin_cirrus_emissive_no","thin_cirrus_reflective_no"}
    if native==raw["fill"] or not raw["valid"][0]<=native<=raw["valid"][1]:
        return None
    if not necessary.issubset(flags) or not flags.intersection({"land-water_flag_land_no_desert","land-water_flag_land_and_desert"}):
        return None
    if "aerosol_quantity:_level_of_uncertainty_in_aerosol_correction_high" in flags:
        return None
    return native*raw["scale"]+raw["offset"]


def weekly(rows):
    weeks={}
    for start in (START, START+timedelta(days=7)):
        days=[r for r in rows if str(start)<=r["day"]<=str(start+timedelta(days=6))]
        assert len({r["day"] for r in days})==7
        week={}
        for name in SITES:
            values=[decode(r,r["points"][name]) for r in days if "points" in r]
            good=[val for val in values if val is not None]
            week[name]={"files":len(values),"valid_days":len(good),"mvc":round(max(good),4) if len(good)>=3 else None}
        weeks[str(start)]=week
    return weeks


if __name__ == "__main__":
    p=argparse.ArgumentParser(); p.add_argument("--out",type=Path,required=True); args=p.parse_args()
    prefix="data/2026/VIIRS-Land_v001_JP113C1_NOAA-20_202611"
    with urlopen(BUCKET+"/?"+urlencode({"list-type":2,"prefix":prefix}),timeout=45) as resp:
        tree=XML.fromstring(resp.read(200000))
    if tree.findtext("{*}IsTruncated")!="false":
        raise ValueError("incomplete NOAA index")
    keys=[e.text for e in tree.findall(".//{*}Key")]
    jobs=[]
    for i in range((END-START).days+1):
        day=START+timedelta(days=i)
        matching=sorted(k for k in keys if day.strftime("_%Y%m%d_") in k)
        jobs.append((day,matching[-1] if matching else None))
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=list(pool.map(get_day,jobs))
    save_json(args.out/"viirs.json.gz",results)
    print(weekly(results))
