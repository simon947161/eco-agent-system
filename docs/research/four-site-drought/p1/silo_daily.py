"""Update four SILO cells from the official annual grids and compare dated ERA5 rows."""
import argparse
import base64
from contextlib import ExitStack
from datetime import date, datetime, timedelta, timezone
import gzip
import hashlib
import json
from pathlib import Path
import re
import tempfile
from time import monotonic

import h5py
import numpy as np

from acquire_silo import S3, SITES, VARIABLES, attr
from diagnose import parse, shared_cutoff
from remote import RangeFile

DAY = timedelta(days=1)
UNITS = dict(zip(VARIABLES, ("mm", "Celsius", "Celsius", "hPa", "hPa", "%", "%", "MJ/m2", "mm", "mm")))
ERA_FIELDS = {"daily_rain": "rain", "max_temp": "tmax", "radiation": "radiation",
              "et_short_crop": "et0", "vp_deficit": "vpd"}


def closed_label(now):
    # A maximum-temperature label D can extend to 09:00 standard time on D+1.
    local = now.astimezone(timezone(timedelta(hours=10)))
    return local.date() - DAY * (1 if local.hour >= 9 else 2)


def era_input(live):
    history = live["history"]
    evidence = history["evidence"]
    raw = base64.b64decode(evidence["inputGzipBase64"], validate=True)
    checksum = hashlib.sha256(raw).hexdigest()
    if evidence["receipt"]["files"]["input.json.gz"] != checksum:
        raise ValueError("ERA5 compressed input hash mismatch")
    snapshot = json.loads(gzip.decompress(raw))
    rows = parse(snapshot)
    cutoff = shared_cutoff(rows, date.fromisoformat(snapshot["as_of"]))
    if str(cutoff) != history["cutoff"] or str(cutoff) != evidence["receipt"]["cutoff_utc"]:
        raise ValueError("ERA5 four-site cutoff mismatch")
    return rows, cutoff, {"source": snapshot["source"], "cutoff": str(cutoff),
                          "inputSha256": checksum, "retrievedAt": snapshot["retrieved_utc"],
                          "requests": {n: s["request"] for n, s in snapshot["sites"].items()},
                          "grid": {n: history["sites"][n]["grid"] for n in SITES}}


class DailyGrid:
    def __init__(self, stack, var, year, points=None, budget=200_000):
        self.var = var
        url = f"{S3}/{var}/{year}.{var}.nc"
        self.source = stack.enter_context(RangeFile(url, budget=budget, request_cap=15))
        file = stack.enter_context(h5py.File(self.source, "r"))
        self.v = v = file[var]
        t = file["time"]
        lat, lon = file["lat"][:], file["lon"][:]
        if (not np.allclose(np.diff(lat), .05) or not np.allclose(np.diff(lon), .05)
                or v.chunks != (1, len(lat), len(lon)) or v.id.get_create_plist().get_nfilters()
                or v.dtype.kind != "i" or v.shape != (len(t), len(lat), len(lon))):
            raise ValueError(f"{var}: unrecognised grid layout")
        self.indices = {}
        self.centres = {}
        for name, (y, x) in (SITES if points is None else points).items():
            r, c = int(np.abs(lat-y).argmin()), int(np.abs(lon-x).argmin())
            if max(abs(lat[r]-y), abs(lon[c]-x)) > .02501:
                raise ValueError(f"{name}: SILO centre mismatch")
            self.indices[name] = r * len(lon) + c
            self.centres[name] = [round(float(lat[r]), 4), round(float(lon[c]), 4)]
        offsets = t[:]
        if (attr(t, "units") != f"days since {year}-01-01"
                or not np.array_equal(offsets, np.arange(len(offsets)))):
            raise ValueError(f"{var}: unexpected time axis")
        self.origin = date(year, 1, 1)
        self.days = {self.origin + int(i)*DAY for i in offsets}
        self.meta = {k: attr(v, k) for k in ("units", "scale_factor", "add_offset", "_FillValue",
                                              "valid_min", "valid_max")}
        if self.meta["units"] != UNITS[var]:
            raise ValueError(f"{var}: unexpected native units")

    def values(self, day, sparse=False):
        v = self.v
        chunk = v.id.get_chunk_info_by_coord(((day-self.origin).days, 0, 0))
        if chunk.byte_offset is None or not chunk.size:
            return {n: None for n in self.indices}
        width = v.dtype.itemsize
        if chunk.size != v.shape[1] * v.shape[2] * width:
            raise ValueError(f"{self.var}: invalid daily layer")
        if sparse:
            return {n: int(np.frombuffer(self.source.part(chunk.byte_offset+i*width, width),
                                         dtype=v.dtype)[0]) for n, i in self.indices.items()}
        start, end = min(self.indices.values()), max(self.indices.values())
        block = self.source.part(chunk.byte_offset+start*width, (end-start+1)*width)
        raw = np.frombuffer(block, dtype=v.dtype)
        return {n: int(raw[i-start]) for n, i in self.indices.items()}


def value_fields(raw, meta):
    if raw is None or raw == meta["_FillValue"]:
        return None, "native_missing"
    if not meta["valid_min"] <= raw <= meta["valid_max"]:
        return None, "outside_valid_range"
    return round(raw * meta["scale_factor"] + meta["add_offset"], 5), "interpolated_grid"


def comparison(var, name, day, era, cutoff):
    if var not in ERA_FIELDS:
        return None, "not_comparable"
    if day > cutoff:
        return None, "after_era5_cutoff"
    value = era[name].get(day, {}).get(ERA_FIELDS[var])
    if value is None:
        return None, "era5_missing"
    if var == "vp_deficit":
        return round(value * 10, 5), "daily_max_different_definition"
    return value, "era5_reanalysis"


def acquire(live, now):
    start = monotonic()
    era, cutoff, era_meta = era_input(live)
    limit = closed_label(now)
    with ExitStack() as stack:
        libraries = {}
        def open_year(year):
            if year not in libraries:
                libraries[year] = {var: DailyGrid(stack,var,year) for var in VARIABLES}
            return libraries[year]

        years = [limit.year]
        near_rollover = limit.month == 1 and limit.day <= 14
        dates = set()
        for year in years:
            try:
                grids = open_year(year)
            except ValueError as exc:
                if year == limit.year and near_rollover and "HTTP 404" in str(exc):
                    years.append(year-1)
                    continue
                raise
            dates.update(set.intersection(*(g.days for g in grids.values())))
            if year == limit.year and near_rollover and not any(d <= min(limit, cutoff) for d in dates):
                years.append(year-1)
        candidates = [d for d in dates if limit-14*DAY <= d <= limit]
        if not candidates:
            raise ValueError("no recent fully elapsed label common to ten SILO axes")
        latest = max(candidates)
        common = max((d for d in dates if d <= min(latest, cutoff) and d >= latest-14*DAY), default=None)
        snapshots = {}
        for day in dict.fromkeys(d for d in [latest,common] if d):
            rows = {name: {} for name in SITES}
            for var, grid in open_year(day.year).items():
                packed = grid.values(day, sparse=day != latest)
                for name, raw in packed.items():
                    value, flag = value_fields(raw, grid.meta)
                    other, other_flag = comparison(var,name,day,era,cutoff)
                    rows[name][var] = dict(silo=value, siloFlag=flag, raw=raw, era5=other, eraFlag=other_flag)
            snapshots[str(day)] = rows
        if not any(row["silo"] is not None for values in snapshots[str(latest)].values() for row in values.values()):
            raise ValueError("latest SILO layer contains no valid four-site values")
        sources = {str(y): {v: {**g.source.receipt(), "native":g.meta, "centres":g.centres,
                                "dtype":g.v.dtype.str, "latestLabel":str(max(g.days))}
                            for v,g in grids.items()} for y,grids in libraries.items()}
    return dict(schema=1, checkedAt=now.isoformat(), status="ok", latest=str(latest),
                common=str(common) if common else None, completedThrough=str(limit),
                units=UNITS, requested=SITES, dates=snapshots, sources=sources, eraSource=era_meta,
                siloSource="Queensland Government SILO, 0.05 degree station-derived grid, CC BY 4.0",
                nativeCellQualityCode=None, cost=dict(
                    requests=sum(g["requested_ranges"] for year in sources.values() for g in year.values()),
                    bytes=sum(g["transferred_bytes"] for year in sources.values() for g in year.values()),
                    seconds=round(monotonic()-start, 2)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", type=Path, required=True)
    parser.add_argument("--live-commit", required=True, help="Git commit containing the supplied live.json")
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.live_commit):
        parser.error("--live-commit requires the full Git SHA")
    now = datetime.now(timezone.utc)
    previous = json.loads(args.previous.read_text(encoding="utf-8")) if args.previous else None
    try:
        batch = acquire(json.loads(args.live.read_text(encoding="utf-8")), now)
        if previous and batch["latest"] < previous["latest"]:
            raise ValueError("upstream day regressed")
        batch["retrievedAt"] = now.isoformat()
        batch["liveCommit"] = args.live_commit
    except Exception as exc:
        if not previous:
            raise
        batch = dict(previous, status="retained", checkedAt=now.isoformat(), error=str(exc)[:300])
    with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as f:
        f.write((json.dumps(batch, ensure_ascii=False,allow_nan=False,indent=2)+"\n").encode())
        temporary = Path(f.name)
    temporary.replace(args.output)
    print(batch["status"], batch["latest"], batch["common"], batch.get("error", ""), batch["cost"])


if __name__ == "__main__":
    main()
