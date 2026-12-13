"""Independent audit of the frozen #231 ERA5 baseline archive and outputs."""
import csv
import gzip
import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).parent
VARIABLES = {
    "temperature_2m_max": "C",
    "precipitation_sum": "mm/day",
    "et0_fao_evapotranspiration": "mm/day",
    "soil_moisture_0_to_100cm_mean": "m3/m3",
}


def mae(errors):
    return statistics.fmean(abs(x) for x in errors) if errors else None


def rmse(errors):
    return math.sqrt(statistics.fmean(x * x for x in errors)) if errors else None


def main():
    raw = json.loads(gzip.open(ROOT / "input.json.gz", "rt", encoding="utf-8").read())
    rerun = json.loads((ROOT / "baseline_results.json").read_text(encoding="utf-8"))
    prior = json.loads((ROOT / "baseline_results_prior.json").read_text(encoding="utf-8"))
    current_rows = list(csv.DictReader((ROOT / "baseline_results.csv").open(encoding="utf-8")))
    old_rows = list(csv.DictReader((ROOT / "baseline_results_prior.csv").open(encoding="utf-8")))

    assert len(current_rows) == len(old_rows) == len(rerun["results"]) == len(prior["results"]) == 24
    assert current_rows == old_rows, "rerun CSV differs from #231 CSV"
    assert rerun["results"] == prior["results"], "rerun metric JSON differs from #231 metric JSON"

    dates_by_site = {}
    site_rows = []
    input_gaps = []
    for site, record in raw["sites"].items():
        daily = json.loads(record["payload"])["daily"]
        dates = daily["time"]
        dates_by_site[site] = dates
        missing_days = []
        parsed = [__import__("datetime").date.fromisoformat(d) for d in dates]
        for a, b in zip(parsed, parsed[1:]):
            if (b - a).days != 1:
                missing_days.append({"after": a.isoformat(), "before": b.isoformat(), "gap_days": (b - a).days - 1})
        input_gaps.extend({"site": site, **g} for g in missing_days)

        n = len(dates)
        train_end = int(n * .70)
        test_start = int(n * .85)
        for variable, unit in VARIABLES.items():
            values = daily[variable]
            null_days = [dates[i] for i, value in enumerate(values) if value is None]
            train = [v for v in values[:train_end] if v is not None]
            low_threshold = sorted(train)[max(0, math.ceil(.10 * len(train)) - 1)]
            for horizon in (1, 3, 7):
                for model in ("persistence", "trailing_7d_mean"):
                    errors, low_errors = [], []
                    for origin in range(test_start - 1, n - horizon):
                        target_i = origin + horizon
                        history = values[max(0, origin - 6):origin + 1]
                        target = values[target_i]
                        if len(history) != 7 or any(v is None for v in history) or target is None:
                            continue
                        pred = values[origin] if model == "persistence" else statistics.fmean(history)
                        error = pred - target
                        errors.append(error)
                        if variable == "soil_moisture_0_to_100cm_mean" and target <= low_threshold:
                            low_errors.append(error)
                    site_rows.append({
                        "site": site, "variable": variable, "unit": unit,
                        "horizon_days": horizon, "baseline": model,
                        "n_samples": len(errors), "mae": round(mae(errors), 6) if errors else None,
                        "rmse": round(rmse(errors), 6) if errors else None,
                        "bias_pred_minus_truth": round(statistics.fmean(errors), 6) if errors else None,
                        "soil_moisture_train_p10_threshold": round(low_threshold, 6) if variable == "soil_moisture_0_to_100cm_mean" else None,
                        "soil_moisture_low_tail_n": len(low_errors) if variable == "soil_moisture_0_to_100cm_mean" else None,
                        "soil_moisture_low_tail_mae": round(mae(low_errors), 6) if low_errors else None,
                    })
            if null_days:
                input_gaps.extend({"site": site, "variable": variable, "missing_value_date": d} for d in null_days)

    with (ROOT / "per_site_results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(site_rows[0]))
        writer.writeheader()
        writer.writerows(site_rows)
    with (ROOT / "per_site_results.json").open("w", encoding="utf-8") as f:
        json.dump(site_rows, f, indent=2, ensure_ascii=False)
        f.write("\n")

    first_dates = {d[0] for d in dates_by_site.values()}
    last_dates = {d[-1] for d in dates_by_site.values()}
    summary = {
        "status": "INDEPENDENT_ARCHIVE_AND_OUTPUT_AUDIT_COMPLETED",
        "source_sha256": rerun["source_sha256"],
        "archive_metadata_as_of": raw["as_of"],
        "retrieved_utc": raw["retrieved_utc"],
        "site_actual_start_dates": {s: d[0] for s, d in dates_by_site.items()},
        "site_actual_end_dates": {s: d[-1] for s, d in dates_by_site.items()},
        "site_day_counts": {s: len(d) for s, d in dates_by_site.items()},
        "all_sites_same_start": len(first_dates) == 1,
        "all_sites_same_end": len(last_dates) == 1,
        "calendar_gaps_or_null_values": input_gaps,
        "frozen_csv_exactly_matches_rerun_csv": current_rows == old_rows,
        "frozen_metric_json_exactly_matches_rerun_metrics": rerun["results"] == prior["results"],
        "pooled_rows": len(current_rows),
        "per_site_rows": len(site_rows),
        "actual_et_caveat": "ET0 FAO reference evapotranspiration is not actual evapotranspiration",
        "soil_moisture_low_tail": "per-site, train-only p10 threshold and test-target errors added in per_site_results.csv",
        "cutoff_note": "The map receipt cutoff_utc=2026-11-25 is not the benchmark sample end; archive request ends 2026-12-01 and retrieval metadata is 2026-12-01T19:51:38.474900Z.",
    }
    (ROOT / "audit_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
