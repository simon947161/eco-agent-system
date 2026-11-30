"""Offline audit of Vhile's winter record and Old Caz Table 4. No simulation."""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from grade.replay import screen, vhile

L_PER_US_GAL = 3.785411784
WATER_KG_PER_L = 1.0
WATER_CP_KJ_PER_KG_K = 4.18


def load_rows():
    with (ROOT / "old_caz.csv").open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def water_kw(gpm, delta_c):
    return gpm * L_PER_US_GAL / 60 * WATER_KG_PER_L * WATER_CP_KJ_PER_KG_K * delta_c


def exchanger(rows):
    points = []
    seen = set()
    for raw in rows:
        number = int(raw["point"])
        if number in seen:
            raise ValueError("Duplicate test point")
        seen.add(number)
        v = {k: float(val) for k, val in raw.items() if k != "point"}
        if not all(math.isfinite(value) for value in v.values()):
            raise ValueError("Non-finite input cannot establish a paired observation")
        if min(v["hot_us_gpm"], v["cold_us_gpm"]) < 0:
            raise ValueError("This table requires forward flow")
        released = water_kw(v["hot_us_gpm"], v["hot_in_C"] - v["hot_out_C"])
        gained = water_kw(v["cold_us_gpm"], v["cold_out_C"] - v["cold_in_C"])
        points.append({"point": number, "cold_out_C": v["cold_out_C"],
                       "positive_transfer_on_both_sides": released > 0 and gained > 0,
                       "hot_release_kW": round(released, 2), "cold_gain_kW": round(gained, 2),
                       "hot_minus_cold_kW": round(released - gained, 2),
                       "cold_minus_reported_kW": round(gained - v["reported_kW"], 2)})
    points.sort(key=lambda p: p["point"])
    return {"paired_operating_points": points,
            "points_positive_on_both_sides": sum(p["positive_transfer_on_both_sides"] for p in points),
            "points_with_outlet_at_or_above_illustrative_C": {
                str(c): sum(p["cold_out_C"] >= c for p in points) for c in (70, 80)},
            "rows_with_published_timestamps": 0}


def roros(bars):
    # #201 recorded the two series at the same readable daily vertices.
    points = json.loads((ROOT.parent / "grade/vhile_points.json").read_bytes())
    graph = vhile(points)
    actual, fixed = graph["common_days_graph_kWh_measured_T_vs_fixed_T"]
    years = [bars["first_quarter_2024"], bars["first_quarter_2025"]]
    periods = {}
    for name, months in [("jan_feb", 2), ("jan_mar", 3)]:
        old, new = [sum(year[:months]) for year in years]
        periods[name] = {"chart_units_2024": old, "chart_units_2025": new,
                         "change_percent_of_2024": round(100 * (new - old) / old, 2)}
    return {"monthly_volume_comparison": periods, "fig_6_8_common_days": graph["readable_pairs"],
            "occluded_dates": graph["occluded_days"],
            "measured_T_and_fixed_T_approx_kWh": [actual, fixed],
            "fixed_minus_measured_pct_of_measured_T": round(100 * (fixed - actual) / actual, 1),
            "measured_minus_fixed_pct_of_fixed_T": graph["common_days_change_percent"]}


def results():
    evidence = json.loads((ROOT / "evidence.json").read_bytes())
    gates = screen(evidence["coverage"])
    # An empty pairing has no overlap fraction, order statistics or recovered kWh.
    for gate in gates.values():
        if gate["status"] == "DATA_NOT_READY":
            gate["source_first_episodes"] = None
            gate["overlap_minutes"] = None
            gate["draw_first_episodes"] = None
            gate["qualified_kWh"] = None
    return {"roros": roros(evidence["roros_fig_6_12"]), "old_caz": exchanger(load_rows()),
            "public_event_coverage": gates}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    actual = results()
    if args.check:
        if actual != json.loads((ROOT / "receipt.json").read_bytes()):
            raise SystemExit("Evidence receipt differs")
        print("PASS: Roros and Old Caz offline receipt")
    else:
        print(json.dumps(actual, indent=2))
