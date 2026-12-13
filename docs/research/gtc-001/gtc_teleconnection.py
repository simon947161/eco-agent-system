"""Bounded exploratory China–Australia monthly rainfall synchrony pilot.

Fetches two small, explicit NASA POWER/MERRA-2 regional monthly boxes, retains
the source responses, computes area-weighted monthly precipitation proxies,
and tests a pre-declared dry-month event definition over lags -6..+6 months.
This does not estimate disaster synchrony or causal teleconnection.
"""
import argparse
import calendar
import gzip
import hashlib
import json
import math
import random
import statistics
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent
START, END = 1981, 2025
REFERENCE = range(1991, 2021)
LAGS = range(-6, 7)
BOOTSTRAPS = 2000
SEED = 232001
PARAMETER = "PRECTOTCORR"  # MERRA-2 corrected precipitation, monthly mean mm/day
REGIONS = {
    "loess_plateau_box": {"lat_min": 34, "lat_max": 40, "lon_min": 104, "lon_max": 112,
                           "display": "Loess Plateau bounding-box proxy (China)"},
    "southern_mdb_box": {"lat_min": -38, "lat_max": -32, "lon_min": 140, "lon_max": 148,
                         "display": "Southern Murray–Darling bounding-box proxy (Australia)"},
}


def get_region(name, box):
    params = {
        "parameters": PARAMETER, "community": "AG",
        "latitude-min": box["lat_min"], "latitude-max": box["lat_max"],
        "longitude-min": box["lon_min"], "longitude-max": box["lon_max"],
        "start": START, "end": END, "format": "JSON",
    }
    url = "https://power.larc.nasa.gov/api/temporal/monthly/regional?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "ClimateOS-GTC-001-research/1.0"})
    with urllib.request.urlopen(req, timeout=90) as response:
        payload = response.read()
        status = response.status
    path = ROOT / f"nasa_power_{name}.json.gz"
    path.write_bytes(gzip.compress(payload, mtime=0))
    return url, status, payload, hashlib.sha256(payload).hexdigest(), path


def parse_series(payload, box):
    data = json.loads(payload)
    features = data.get("features", [])
    if not features:
        raise ValueError("POWER regional response has no grid-cell features")
    monthly_by_key = {}
    cell_counts = {}
    for feature in features:
        lon, lat = feature["geometry"]["coordinates"][:2]
        vals = feature["properties"]["parameter"][PARAMETER]
        weight = math.cos(math.radians(lat))
        for key, value in vals.items():
            if len(key) != 6 or not key.isdigit():  # monthly endpoint also adds YYYY13 annual aggregate
                continue
            year, month = int(key[:4]), int(key[4:])
            if year < START or year > END or not 1 <= month <= 12:
                continue
            if value is None or value == -999:
                continue
            series_key = f"{year:04d}-{month:02d}"
            bucket = monthly_by_key.setdefault(series_key, [0.0, 0.0])
            bucket[0] += float(value) * weight
            bucket[1] += weight
            cell_counts[series_key] = cell_counts.get(series_key, 0) + 1
    dates, totals, counts = [], [], []
    for y in range(START, END + 1):
        for m in range(1, 13):
            key = f"{y:04d}-{m:02d}"
            numerator, denominator = monthly_by_key.get(key, (0.0, 0.0))
            dates.append(key)
            totals.append((numerator / denominator) * calendar.monthrange(y, m)[1] if denominator else None)
            counts.append(cell_counts.get(key, 0))
    in_box = all(box["lat_min"] <= f["geometry"]["coordinates"][1] <= box["lat_max"] and
                 box["lon_min"] <= f["geometry"]["coordinates"][0] <= box["lon_max"] for f in features)
    return data, dates, totals, counts, in_box


def event_thresholds(dates, values, q):
    thresholds = {}
    for m in range(1, 13):
        sample = [v for d, v in zip(dates, values) if int(d[5:7]) == m and int(d[:4]) in REFERENCE and v is not None]
        if len(sample) < 20:
            raise ValueError(f"insufficient reference values for month {m}: {len(sample)}")
        ordered = sorted(sample)
        thresholds[m] = ordered[max(0, math.ceil(q * len(ordered)) - 1)]
    return thresholds


def percentile(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, max(0, math.ceil(q * len(values)) - 1))]


def rr_stat(a, b, indices):
    pairs = [(a[i], b[i]) for i in indices if a[i] is not None and b[i] is not None]
    source_events = sum(x == 1 for x, _ in pairs)
    target_events = sum(y == 1 for _, y in pairs)
    joint = sum(x == 1 and y == 1 for x, y in pairs)
    n = len(pairs)
    if not n or not source_events or not target_events:
        return {"n_month_pairs": n, "n_source_events": source_events, "n_target_events": target_events,
                "n_joint": joint, "p_target_baseline": target_events / n if n else None,
                "p_target_given_source": joint / source_events if source_events else None,
                "risk_ratio": None, "risk_difference": None}
    p0, p1 = target_events / n, joint / source_events
    return {"n_month_pairs": n, "n_source_events": source_events, "n_target_events": target_events,
            "n_joint": joint, "p_target_baseline": p0, "p_target_given_source": p1,
            "risk_ratio": p1 / p0 if p0 else None, "risk_difference": p1 - p0}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="use retained gzip API responses; perform no network request")
    args = parser.parse_args()
    start = time.perf_counter()
    regions = {}
    metadata = {}
    for name, box in REGIONS.items():
        path = ROOT / f"nasa_power_{name}.json.gz"
        if args.offline:
            compressed = path.read_bytes()
            payload = gzip.decompress(compressed)
            url = "https://power.larc.nasa.gov/api/temporal/monthly/regional?retained-response"
            status = "RETAINED_OFFLINE"
            sha = hashlib.sha256(payload).hexdigest()
        else:
            url, status, payload, sha, path = get_region(name, box)
        data, dates, values, counts, in_box = parse_series(payload, box)
        regions[name] = {"dates": dates, "values": values, "counts": counts}
        metadata[name] = {
            "display": box["display"], "bbox": {k: box[k] for k in ("lat_min", "lat_max", "lon_min", "lon_max")},
            "http_status": status, "request_url": url, "response_sha256": sha,
            "compressed_response": path.name, "response_bytes": len(payload), "grid_cells": len(data.get("features", [])),
            "all_cells_inside_requested_box": in_box, "years_with_data": sorted({d[:4] for d, v in zip(dates, values) if v is not None}),
            "missing_months": [d for d, v in zip(dates, values) if v is None],
            "sample_grid_coordinates": [f["geometry"]["coordinates"][:2] for f in data.get("features", [])[:4]],
            "source": data.get("header", {}).get("sources"),
            "source_units": data.get("parameters", {}).get(PARAMETER, {}).get("units"),
            "source_time_standard": data.get("header", {}).get("time_standard"),
            "grid_cell_count_by_month_min_max": [min(counts), max(counts)],
        }
    a_region, b_region = tuple(REGIONS.keys())
    a_dates = regions[a_region]["dates"]
    assert a_dates == regions[b_region]["dates"]
    a_values, b_values = regions[a_region]["values"], regions[b_region]["values"]
    dates = a_dates

    # Fixed monthly-climatology dry-month definition: regional precip <= local calendar-month p20,
    # with thresholds fitted only from the fixed 1991–2020 reference interval.
    a_cut = event_thresholds(dates, a_values, .20)
    b_cut = event_thresholds(dates, b_values, .20)
    a_dry = [None if v is None else int(v <= a_cut[int(d[5:7])]) for d, v in zip(dates, a_values)]
    b_dry = [None if v is None else int(v <= b_cut[int(d[5:7])]) for d, v in zip(dates, b_values)]
    a_wet_cut = event_thresholds(dates, a_values, .80)
    b_wet_cut = event_thresholds(dates, b_values, .80)
    a_wet = [None if v is None else int(v >= a_wet_cut[int(d[5:7])]) for d, v in zip(dates, a_values)]
    b_wet = [None if v is None else int(v >= b_wet_cut[int(d[5:7])]) for d, v in zip(dates, b_values)]

    n_total = len(dates)
    by_year = {y: [i for i, d in enumerate(dates) if int(d[:4]) == y] for y in range(START, END + 1)}
    lag_results = []
    rng = random.Random(SEED)
    for lag in LAGS:
        indices = [(i, i + lag) for i in range(n_total) if 0 <= i + lag < n_total]
        target_at_lag = [None] * n_total
        valid_indices = []
        for i, j in indices:
            target_at_lag[i] = b_dry[j]
            if a_dry[i] is not None and b_dry[j] is not None:
                valid_indices.append(i)
        observed = rr_stat(a_dry, target_at_lag, valid_indices)

        # Paired month rows are clustered by source calendar year; year-cluster bootstrap preserves within-year serial/seasonal structure.
        groups = {y: [i for i in valid_indices if int(dates[i][:4]) == y] for y in range(START, END + 1)}
        boot_rr, boot_rd = [], []
        years = list(range(START, END + 1))
        for _ in range(BOOTSTRAPS):
            picks = [rng.choice(years) for _ in years]
            sampled_pairs = []
            for y in picks:
                for i in groups[y]:
                    j = i + lag
                    sampled_pairs.append((a_dry[i], b_dry[j]))
            source_n = sum(a == 1 for a, _ in sampled_pairs)
            target_n = sum(b == 1 for _, b in sampled_pairs)
            joint_n = sum(a == 1 and b == 1 for a, b in sampled_pairs)
            n = len(sampled_pairs)
            if source_n and target_n and n:
                p0, p1 = target_n / n, joint_n / source_n
                boot_rr.append(p1 / p0 if p0 else 1.0)
                boot_rd.append(p1 - p0)
        observed["rr_ci95_block_bootstrap"] = [round(percentile(boot_rr, .025), 6), round(percentile(boot_rr, .975), 6)] if boot_rr else None
        observed["risk_difference_ci95_block_bootstrap"] = [round(percentile(boot_rd, .025), 6), round(percentile(boot_rd, .975), 6)] if boot_rd else None
        observed["lag_months_b_after_a"] = lag
        lag_results.append(observed)

    # Family-wise circular year-shift maximum-|log(RR)| null. For each lag,
    # use the same source/target alignment as the observed statistic.
    observed_max = max(abs(math.log(r["risk_ratio"])) for r in lag_results if r["risk_ratio"] and r["risk_ratio"] > 0)
    null_max = []
    for shift_years in range(1, END - START + 1):
        shift = shift_years * 12
        shifted_b = b_dry[-shift:] + b_dry[:-shift]
        stats = []
        for lag in LAGS:
            target_at_lag = [None] * n_total
            valid = []
            for i in range(n_total):
                j = i + lag
                if 0 <= j < n_total and a_dry[i] is not None and shifted_b[j] is not None:
                    target_at_lag[i] = shifted_b[j]
                    valid.append(i)
            stat = rr_stat(a_dry, target_at_lag, valid)
            if stat["risk_ratio"] and stat["risk_ratio"] > 0:
                stats.append(abs(math.log(stat["risk_ratio"])))
        if stats:
            null_max.append(max(stats))
    family_p = (1 + sum(v >= observed_max for v in null_max)) / (1 + len(null_max)) if null_max else None

    # Lag-0 wet and dry synchrony is reported separately; not merged into a single hazard index.
    wet0 = rr_stat(a_wet, b_wet, list(range(n_total)))
    dry0 = next(r for r in lag_results if r["lag_months_b_after_a"] == 0)
    result = {
        "status": "COMPLETED_EXPLORATORY_SHARED_REANALYSIS_ASSOCIATION_ONLY",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": "NASA POWER Monthly Regional API, meteorological PRECTOTCORR from MERRA-2",
        "parameter_definition": "Corrected precipitation monthly average daily rate (mm/day), multiplied by actual calendar days to get mm/month; cos(latitude)-weighted mean across API grid points in each fixed bbox.",
        "analysis_period": [dates[0], dates[-1]], "n_months": n_total,
        "dry_event_definition": "For each region and calendar month, precipitation total <= its calendar-month 20th percentile fitted on 1991–2020; event is one dry month, not a multi-month drought or disaster.",
        "reference_period": ["1991-01", "2020-12"],
        "lag_window_months_b_after_a": [min(LAGS), max(LAGS)],
        "bootstrap": {"method": "resample 45 origin-year clusters; 12 monthly paired observations retained within each sampled year", "replicates": BOOTSTRAPS, "seed": SEED},
        "null_test": {"method": "all non-zero circular shifts of destination event series by whole-year blocks; max absolute log risk ratio across 13 lags", "n_shifts": len(null_max), "familywise_p": family_p,
                      "caveat": "Only 44 distinct shifts; no ENSO/IOD/SAM covariate conditioning, no causal interpretation."},
        "dry_lag_results": lag_results,
        "wet_lag0_sensitivity": wet0,
        "regions": metadata,
        "runtime_seconds_wall": round(time.perf_counter() - start, 3),
        "limitations": ["Reanalysis-derived model precipitation, not station observations or disaster losses.",
                        "Bounding-box proxies are not authoritative Loess Plateau or Murray-Darling Basin polygons.",
                        "Regional grids and monthly means may smooth extremes; NASA POWER source/model lineage must be retained.",
                        "Season-specific thresholding and whole-year circular shifts address some seasonality/autocorrelation but do not control ENSO, IOD, SAM, trends, or all confounding.",
                        "Risk ratio is an exploratory association statistic; lag does not establish causal direction.",
                        "Bootstrap intervals are descriptive year-cluster intervals and have limited effective sample size."],
        "citation": "These data were obtained from the NASA Langley Research Center POWER Project funded through the NASA Earth Science Directorate Applied Science Program.",
    }
    (ROOT / "teleconnection_results.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "period": result["analysis_period"], "n_months": n_total,
                      "n_grid_cells": {n: m["grid_cells"] for n, m in metadata.items()},
                      "missing_months": {n: len(m["missing_months"]) for n, m in metadata.items()},
                      "dry_lag0": dry0, "wet_lag0": wet0, "familywise_p": family_p,
                      "runtime_wall_s": result["runtime_seconds_wall"]}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
