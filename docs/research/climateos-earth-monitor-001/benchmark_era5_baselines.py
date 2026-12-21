"""Small rolling-origin baseline check over the archived ERA5 reanalysis snapshot.

This is not an observation-backed skill evaluation and does not execute TSLib.
Only Python standard library is required. Input is the existing, licensed
GitHub archive snapshot, not newly fetched source data.
"""
import gzip
import json
import math
import statistics
import argparse
import time
from pathlib import Path

OUT = Path(__file__).parent
VARIABLES = {
    "temperature_2m_max": "°C",
    "precipitation_sum": "mm/day",
    "et0_fao_evapotranspiration": "mm/day",
    "soil_moisture_0_to_100cm_mean": "m³/m³",
}
HORIZONS = (1, 3, 7)


def rmse(values):
    return math.sqrt(sum(x * x for x in values) / len(values))


def percentile90(values):
    ordered = sorted(values)
    return ordered[math.ceil(0.9 * len(ordered)) - 1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=OUT / "input.json.gz",
                        help="existing gzip archive snapshot; excluded from the Draft PR")
    args = parser.parse_args()
    wall_start = time.perf_counter()
    cpu_start = time.process_time()
    source = args.input
    data = json.loads(gzip.open(source, "rt", encoding="utf-8").read())
    sites = data["sites"]
    sample_last_date = None
    output = []
    for variable, unit in VARIABLES.items():
        for horizon in HORIZONS:
            predictions = {"persistence": [], "trailing_7d_mean": []}
            truths = []
            training_values = []
            total_lengths = []
            for site, record in sites.items():
                payload = json.loads(record["payload"])
                daily = payload["daily"]
                dates = daily["time"]
                sample_last_date = sample_last_date or dates[-1]
                values = daily[variable]
                n = len(dates)
                train_end = int(n * 0.70)
                validation_end = int(n * 0.85)
                test_start = validation_end
                total_lengths.append(n)
                training_values.extend(v for v in values[:train_end] if v is not None)
                for origin in range(test_start - 1, n - horizon):
                    target_index = origin + horizon
                    history = values[max(0, origin - 6):origin + 1]
                    if len(history) != 7 or any(v is None for v in history):
                        continue
                    target = values[target_index]
                    if target is None:
                        continue
                    predictions["persistence"].append((values[origin], target))
                    predictions["trailing_7d_mean"].append((statistics.fmean(history), target))
            threshold = percentile90(training_values)
            for model, pairs in predictions.items():
                errors = [pred - truth for pred, truth in pairs]
                extreme = [abs(pred - truth) for pred, truth in pairs if truth > threshold]
                output.append({
                    "variable": variable,
                    "unit": unit,
                    "horizon_days": horizon,
                    "baseline": model,
                    "n_sites": len(sites),
                    "n_samples": len(pairs),
                    "mae": round(statistics.fmean(abs(x) for x in errors), 6),
                    "rmse": round(rmse(errors), 6),
                    "bias_pred_minus_truth": round(statistics.fmean(errors), 6),
                    "train_p90_threshold": round(threshold, 6),
                    "extreme_n": len(extreme),
                    "extreme_mae": round(statistics.fmean(extreme), 6) if extreme else None,
                    "archive_days_per_site": sorted(set(total_lengths)),
                    "split": "first 70% train / next 15% validation / final 15% test; rolling-origin test",
                    "target_source": "Copernicus ERA5 reanalysis via archived Open-Meteo API payload",
                })
    result = {
        "status": "COMPLETED_BASELINES_ONLY",
        "source_sha256": __import__("hashlib").sha256(source.read_bytes()).hexdigest(),
        "source_as_of": data["as_of"],
        "source_retrieved_utc": data["retrieved_utc"],
        "source_first_date": data["first_date"],
        "source_last_date": sample_last_date,
        "source_days_per_site": {s: len(json.loads(r["payload"])["daily"]["time"]) for s, r in sites.items()},
        "source": data["source"],
        "source_is_observation": False,
        "model_comparison": "TSLib/DLinear/AI not executed",
        "results": output,
        "runtime_seconds_wall": round(time.perf_counter() - wall_start, 6),
        "runtime_seconds_cpu": round(time.process_time() - cpu_start, 6),
    }
    (OUT / "baseline_results.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = ["variable,unit,horizon_days,baseline,n_samples,mae,rmse,bias_pred_minus_truth,train_p90_threshold,extreme_n,extreme_mae"]
    for row in output:
        lines.append(",".join(str(row[k]) for k in (
            "variable", "unit", "horizon_days", "baseline", "n_samples", "mae", "rmse",
            "bias_pred_minus_truth", "train_p90_threshold", "extreme_n", "extreme_mae")))
    (OUT / "baseline_results.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "source_sha256": result["source_sha256"],
        "date_range": [result["source_first_date"], sample_last_date],
        "days_per_site": result["source_days_per_site"],
        "rows": len(output),
        "runtime_seconds_wall": result["runtime_seconds_wall"],
        "runtime_seconds_cpu": result["runtime_seconds_cpu"],
        "csv": "baseline_results.csv",
        "json": "baseline_results.json",
    }, indent=2))


if __name__ == "__main__":
    main()
