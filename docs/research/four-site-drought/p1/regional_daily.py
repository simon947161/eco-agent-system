"""Snowy Monaro and Kosciuszko daily point-grid extension. No forecast or gap-fill."""
import argparse
import base64
from contextlib import ExitStack
from datetime import date, datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import tempfile
from time import monotonic
from urllib.parse import urlencode
from urllib.request import urlopen

from silo_daily import DAY, DailyGrid, UNITS, VARIABLES, closed_label, value_fields
from diagnose import URL

REGISTER = Path(__file__).with_name("regional-geography.json")
ERA = {
    "daily_rain": ("precipitation_sum","mm"), "et_short_crop": ("et0_fao_evapotranspiration","mm"),
    "max_temp": ("temperature_2m_max","°C"), "min_temp": ("temperature_2m_min","°C"),
    "radiation": ("shortwave_radiation_sum","MJ/m²"), "vp_deficit": ("vapour_pressure_deficit_max","kPa"),
    "soil": ("soil_moisture_0_to_100cm_mean","m³/m³"), "snow": ("snowfall_sum","cm"),
}
def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def era_batch(sites, latest):
    start = latest - 12*DAY
    days = [str(start+i*DAY) for i in range(13)]
    rows, sources, grids = {}, [], {}
    for i in range(0,len(sites),8):
        group = sites[i:i+8]
        params = dict(latitude=",".join(str(s["lat"]) for s in group),
                      longitude=",".join(str(s["lon"]) for s in group), models="era5",timezone="GMT",
                      start_date=str(start),end_date=str(latest),daily=",".join(k for k,_ in ERA.values()))
        uri = URL+"?"+urlencode(params)
        with urlopen(uri,timeout=45) as response:
            raw = response.read(256_001)
        if len(raw)>256_000:
            raise ValueError("ERA5 response exceeds region request budget")
        parts = json.loads(raw)
        if len(parts)!=len(group):
            raise ValueError("ERA5 location count mismatch")
        for j,(part,site) in enumerate(zip(parts,group)):
            y,x = part["latitude"],part["longitude"]
            if (part.get("location_id",0)!=j or max(abs(y-site["lat"]),abs(x-site["lon"]))>.26
                    or part["utc_offset_seconds"]!=0 or part["daily"]["time"]!=days):
                raise ValueError("ERA5 position or daily calendar mismatch: "+site["name"])
            values = {}
            for key,(field,unit) in ERA.items():
                arr = part["daily"][field]
                if len(arr)!=len(days) or part["daily_units"][field]!=unit:
                    raise ValueError("unexpected ERA5 unit or length for "+key)
                for d,v in zip(days,arr):
                    if v is not None and (not math.isfinite(v) or (key not in {"max_temp","min_temp"} and v<0) or (key=="soil" and v>1)):
                        raise ValueError("invalid ERA5 value for "+key)
                    values.setdefault(d,{})[key] = round(v*10,5) if v is not None and key=="vp_deficit" else v
            rows[site["name"]] = values
            grids[site["name"]] = [y,x]
        sources.append(dict(url=uri,bytes=len(raw),sha256=digest(raw),
                            gzipBase64=base64.b64encode(gzip.compress(raw,mtime=0)).decode()))
    common = max((d for d in days if all(all(r[d][k] is not None for k in ("daily_rain","et_short_crop")) for r in rows.values())),default=None)
    return rows,grids,sources,common


def acquire(parent_bytes, now):
    started = monotonic()
    parent = json.loads(parent_bytes)
    latest = date.fromisoformat(parent["latest"])
    limit = closed_label(now)
    if parent["status"]!="ok" or not limit-14*DAY<=latest<=limit:
        raise ValueError("original four-site SILO reference stale or unavailable")
    register_bytes = REGISTER.read_bytes().replace(b"\r\n", b"\n")
    sites = json.loads(register_bytes)["sites"]
    points = {p["name"]:(p["lat"],p["lon"]) for p in sites}
    era,era_grids,era_sources,common = era_batch(sites,latest)
    labels = list(dict.fromkeys(d for d in [str(latest),common] if d))
    result = {d:{n:{"silo":{},"era5":era[n][d]} for n in points} for d in labels}
    sources,centres = {},{}
    for yr in sorted({d[:4] for d in labels}):
        sources[yr] = {}
        for var in VARIABLES:
            with ExitStack() as stack:
                grid = DailyGrid(stack,var,int(yr),points=points,budget=330_000)
                if centres and centres!=grid.centres:
                    raise ValueError("inconsistent SILO grid registration")
                centres = grid.centres
                for d in [k for k in labels if k[:4]==yr]:
                    day = date.fromisoformat(d)
                    if day not in grid.days:
                        raise ValueError("regional date outside native SILO axis")
                    for n,raw in grid.values(day).items():
                        val,flag = value_fields(raw,grid.meta)
                        result[d][n]["silo"][var] = [val,flag,raw]
                sources[yr][var] = dict(grid.source.receipt(),native=grid.meta)
    if not any(c[0] is not None for r in result[str(latest)].values() for c in r["silo"].values()):
        raise ValueError("all SILO values missing on latest date")
    cost=dict(requests=len(era_sources)+sum(s["requested_ranges"] for y in sources.values() for s in y.values()),
              bytes=sum(s["bytes"] for s in era_sources)+sum(s["transferred_bytes"] for y in sources.values() for s in y.values()),
              seconds=round(monotonic()-started,2))
    return dict(schema=1,status="ok",latest=str(latest),common=common,checkedAt=now.isoformat(),retrievedAt=now.isoformat(),
                parentSha256=digest(parent_bytes.replace(b"\r\n", b"\n")),registerSha256=digest(register_bytes),siloGrid=centres,eraGrid=era_grids,
                dates=result,siloSources=sources,eraSources=era_sources,cost=cost,units=dict(UNITS,soil="m³/m³",snow="cm"),
                eraModel="ERA5 via Open-Meteo / UTC; VPD maximum converted kPa to hPa; snowfall is fresh snowfall",
                siloQuality="Native station-quality flags unavailable at grid-cell level")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--silo",type=Path,required=True,help="current four-site silo-daily.json")
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    previous=json.loads(args.output.read_bytes()) if args.output.exists() else None
    now=datetime.now(timezone.utc)
    try:
        data=acquire(args.silo.read_bytes(),now)
        if previous and data["latest"]<previous["latest"]:
            raise ValueError("SILO date regressed")
    except Exception as error:
        if not previous:
            raise
        data=dict(previous,status="retained",checkedAt=now.isoformat(),error=str(error)[:350])
    with tempfile.NamedTemporaryFile(dir=args.output.parent,delete=False) as f:
        f.write((json.dumps(data,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n").encode())
    Path(f.name).replace(args.output)
    print(data["status"],data["latest"],data["common"],len(data["siloGrid"]),data["cost"],data.get("error",""))
    if data["status"]!="ok":
        raise SystemExit(2)


if __name__=="__main__":
    main()
