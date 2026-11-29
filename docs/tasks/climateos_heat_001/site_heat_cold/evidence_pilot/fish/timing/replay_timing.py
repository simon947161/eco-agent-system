"""Reproduce the preregistered electrical-meter timing checks, using only local files."""
import argparse
import csv
import hashlib
import io
import json
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
FISH = HERE.parent
sys.path.insert(0, str(FISH))
import replay as hourly

DAILY = FISH / "source/03_daily_energy_data.txt"
DAILY_MD5 = "fcc3c636c1f559c59053f5fa2c4446ec"
PROTOCOL = "f5ccb5ed7dfbd98fdca0597f9770a14e3a466261"
DAILY_FIELDS = ["date (dd.mm.yyyy)", "TEC_daily (MWh)", "temperature_type",
                "avg_ambient_temperature (°C)", "load_elboiler_relative (-)"]


def balanced_grid(rows):
    grid = defaultdict(dict)
    for stamp, ref, boiler in rows:
        day, hour = stamp.date(), stamp.hour
        if stamp.minute or stamp.second or hour in grid[day]:
            raise ValueError("duplicate or off-hour timestamp")
        grid[day][hour] = (Fraction(ref), Fraction(boiler))
    if len(grid) < 2 or any(set(hours) != set(range(24)) for hours in grid.values()):
        raise ValueError("incomplete date-by-clock grid")
    return dict(grid)


def tail_mean(group, count, high):
    if not 0 < count <= len(group) // 2:
        raise ValueError("two tails must fit")
    cut = sorted(x for x, y in group)[-count if high else count - 1]
    inside = [y for x, y in group if (x > cut if high else x < cut)]
    tied = [y for x, y in group if x == cut]
    remaining = count - len(inside)
    return (sum(inside) + Fraction(remaining, len(tied)) * sum(tied)) / count


def contrast(group, count):
    lo, hi = (tail_mean(group, count, high) for high in (False, True))
    return {"low_kw": lo, "high_kw": hi, "delta_kw": hi - lo}


def strata(groups, count):
    by_group = {str(key): contrast(group, count) for key, group in groups.items()}
    values = [v["delta_kw"] for v in by_group.values()]
    return {"groups": by_group, "hours_per_tail_per_group": count,
            "mean_delta_kw": mean(values), "negative": sum(v < 0 for v in values),
            "zero": values.count(0), "positive": sum(v > 0 for v in values)}


def adjusted_slope(grid):
    """Within-date and within-clock slope in kW boiler per +100 kW refrigeration."""
    residuals = []
    for index in (0, 1):
        date_means = {d: mean(row[h][index] for h in row) for d, row in grid.items()}
        clock_means = {h: mean(row[h][index] for row in grid.values()) for h in range(24)}
        grand = mean(date_means.values())
        residuals.append([row[h][index] - date_means[d] - clock_means[h] + grand
                          for d, row in grid.items() for h in range(24)])
    x, y = residuals
    xx = sum(a * a for a in x)
    return 100 * sum(a * b for a, b in zip(x, y)) / xx if xx else None


def crossed_slope(grid):
    """Independent slope from every two-date, two-clock rectangle."""
    xx = xy = n = 0
    for a, b in combinations(grid.values(), 2):
        for h, k in combinations(range(24), 2):
            x, y = (a[h][i] - a[k][i] - b[h][i] + b[k][i] for i in (0, 1))
            xx += x * x
            xy += x * y
            n += 1
    return (100 * xy / xx if xx else None), n


def direction(day_delta, hour_delta, slope, omitted):
    metrics = {"within_date": day_delta, "within_clock": hour_delta, "adjusted": slope,
               **{"omit_" + str(d): value for d, value in omitted.items()}}
    undefined = [key for key, v in metrics.items() if v is None]
    nonnegative = [key for key, v in metrics.items() if v is not None and v >= 0]
    if undefined:
        status = "NOT_ESTIMABLE"
    elif nonnegative:
        status = "DIRECTION_NOT_PRESERVED"
    else:
        status = "WINDOW_DIRECTION_PRESERVED"
    return {"status": status, "nonnegative": nonnegative, "undefined": undefined}


def hourly_results(raw):
    _, audit = hourly.calculate(raw)
    grid = balanced_grid(hourly.parse(raw))
    by_day = {d: list(row.values()) for d, row in grid.items()}
    by_clock = {f"{h:02d}:00": [row[h] for row in grid.values()] for h in range(24)}
    pooled = [v for group in by_day.values() for v in group]
    day_report, clock_report = strata(by_day, 6), strata(by_clock, 2)
    beta = adjusted_slope(grid)
    verify, rectangles = crossed_slope(grid)
    if (beta is None) != (verify is None):
        raise ArithmeticError("slope estimability differs")
    difference = abs(beta - verify) if beta is not None else None
    if difference is not None and difference > Fraction(1, 10**8):
        raise ArithmeticError("independent slopes disagree")
    omitted = {str(drop): adjusted_slope({d: row for d, row in grid.items() if d != drop})
               for drop in grid}
    report = {"input_sha256": audit["input_sha256"], "clean_sha256": audit["clean_sha256"],
              "window": [str(min(grid)), str(max(grid))], "hours": len(pooled),
              "zero_ref_hours": sum(x == 0 for x, y in pooled),
              "zero_boiler_hours": sum(y == 0 for x, y in pooled),
              "pooled_60_per_tail": contrast(pooled, 60), "within_date": day_report,
              "within_clock": clock_report, "adjusted_kw_per_100kw": beta,
              "leave_one_date_out_kw_per_100kw": omitted,
              "four_point_check": {"rectangles": rectangles, "kw_per_100kw": verify,
                                   "absolute_difference": difference, "tolerance": 1e-8},
              "decision": direction(day_report["mean_delta_kw"], clock_report["mean_delta_kw"],
                                    beta, omitted)}
    boiler_by_date = {d: mean(y for x, y in row.values()) for d, row in grid.items()}
    return report, boiler_by_date


def annual_context(raw, hourly_means):
    md5 = hashlib.md5(raw).hexdigest()
    if md5 != DAILY_MD5:
        raise ValueError("daily publisher MD5 mismatch")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="\t")
    if reader.fieldnames != DAILY_FIELDS:
        raise ValueError("daily schema mismatch")
    series = {}
    for record in reader:
        d = datetime.strptime(record[DAILY_FIELDS[0]], "%d.%m.%Y").date()
        v = Fraction(record[DAILY_FIELDS[-1]].replace(",", "."))
        if d in series or not 0 <= v <= 1:
            raise ValueError("duplicate date or relative boiler load outside [0, 1]")
        series[d] = v
    dates = sorted(series)
    if dates != [date(2021, 1, 1) + timedelta(days=i) for i in range(365)]:
        raise ValueError("daily calendar incomplete")
    peak_dates = [str(d) for d in dates if series[d] == 1]
    if "2021-12-03" not in peak_dates:
        raise ValueError("source reference maximum not present")
    n = len(hourly_means)
    sample = mean(series[d] for d in hourly_means)
    others = [v for d, v in series.items() if d not in hourly_means]
    windows = [mean(series[d] for d in dates[i:i+n]) for i in range(len(dates)-n+1)]
    less, same = sum(v < sample for v in windows), windows.count(sample)
    hourly_peak = max(hourly_means.values())
    daily_peak = max(series[d] for d in hourly_means)
    # Supplemental source check. Compare profiles only after scaling each to its own peak.
    mismatch = max(abs(hourly_means[d]/hourly_peak - series[d]/daily_peak) for d in hourly_means)
    return {"status": "VERIFIED", "input_md5": md5, "input_sha256": hashlib.sha256(raw).hexdigest(),
            "unit": "fraction of peak daily electric boiler energy in 2021",
            "days": len(dates), "sample_days": n, "remaining_days": len(others),
            "peak_dates": peak_dates, "missing_boiler_days": 0, "imputed_boiler_days": 0,
            "minimum": min(series.values()), "maximum": max(series.values()),
            "sample_mean": sample, "remaining_mean": mean(others),
            "overlapping_windows": len(windows), "lower": less, "equal": same,
            "higher": len(windows) - less - same,
            "supplemental_profile_check": {
                "hourly_profile_peak_dates": [str(d) for d, v in hourly_means.items() if v == hourly_peak],
                "daily_profile_peak_dates": [str(d) for d in hourly_means if series[d] == daily_peak],
                "max_absolute_difference_ppm_of_window_peak": mismatch * 1_000_000}}


def rounded(value):
    if isinstance(value, Fraction):
        return round(float(value), 9)
    raise TypeError(type(value).__name__)


def make_receipt():
    report, hourly_means = hourly_results(hourly.INPUT.read_bytes())
    try:
        daily = annual_context(DAILY.read_bytes(), hourly_means)
    except (OSError, ValueError, ZeroDivisionError) as error:
        daily = {"status": "NOT_VERIFIED", "reason": str(error)}
    return {"protocol_commit": PROTOCOL, "source_doi": "10.5281/zenodo.6563580",
            "hourly": report, "annual_context": daily,
            "recoverable_heat_and_storage_return": "DATA_NOT_READY"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", type=Path, metavar="FILE")
    mode.add_argument("--check", type=Path, metavar="FILE")
    args = parser.parse_args()
    result = (json.dumps(make_receipt(), default=rounded, indent=2, allow_nan=False) + "\n").encode()
    if args.write:
        args.write.write_bytes(result)
    elif args.check:
        if result != args.check.read_bytes():
            raise SystemExit("FAIL: receipt differs")
        print("PASS: byte-identical timing receipt")
    else:
        sys.stdout.buffer.write(result)
