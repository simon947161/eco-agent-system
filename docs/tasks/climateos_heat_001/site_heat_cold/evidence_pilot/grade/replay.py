"""Replay the public HW-04 and NÖM evidence offline. Python 3.10+ and Pillow."""
import argparse
import hashlib
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from statistics import median

from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from roros import replay as meters


def existing_clock():
    files = meters.checked_files()
    windows = {}
    for period, prefix in [("march_2023", "10497515/05"), ("june_2023", "10497515/06")]:
        ratios = []
        first = last = None
        for count, row in enumerate(meters.read_csv(files, prefix), 1):
            first = first or row["timestamp"]
            last = row["timestamp"]
            flow = meters.number(row["mdot_drain"])
            kw = meters.number(row["Qdot_from_mdot_drain"])
            if flow > 0 and math.isfinite(flow) and math.isfinite(kw):
                ratios.append(kw / flow)
        windows[period] = {
            "first": first, "last": last, "rows": count, "positive_flow_power_pairs": len(ratios),
            "median_published_kW_per_original_flow_unit": round(median(ratios), 6),
        }
    table = meters.read_csv(files, "22877098/02")
    start, end = date(2025, 1, 17), date(2025, 2, 3)
    overlap = 0
    first = last = None
    for count, row in enumerate(table, 1):
        last = row["timestamp"]
        first = first or last
        overlap += start <= date.fromisoformat(last[:10]) <= end
    windows["year_2024"] = {"first": first, "last": last, "rows": count,
                            "timestamps_in_fig_6_7_date_window": overlap}
    return windows


def vhile(points):
    # Raster axes in the original embedded figures. The numerical precision
    # represents how closely the published plot can be read, not meter accuracy.
    envelope = {day: [round(15 + (514 - y) * 35 / 493, 1) for y in ys]
                for day, ys in points["fig_6_7_T2_daily_y_px_low_high"].items()}
    dates_skipped, sums = [], [0.0, 0.0]
    pairs = points["fig_6_8_daily_y_px_red_blue"]
    for i, pair in enumerate(pairs):
        if None in pair:
            dates_skipped.append((date(2025, 1, 18) + timedelta(days=i)).isoformat())
            continue
        for j, y in enumerate(pair):
            sums[j] += (505 - y) * 600 / (505 - 43)
    return {"tank_inlet_T2_visible_day_range_C": envelope, "fig_6_8_days": len(pairs),
            "readable_pairs": len(pairs) - len(dates_skipped), "occluded_days": dates_skipped,
            "common_days_graph_kWh_measured_T_vs_fixed_T": [round(q) for q in sums],
            "common_days_change_percent": round(100 * (sums[0] / sums[1] - 1), 1)}


def noem():
    raw = ROOT / "noem9.png"
    if hashlib.sha256(raw.read_bytes()).hexdigest() != (
        "f71892d2eaafeca14b7f452cd57c7fe0d20ce5cbefc3883d29fe1a04f52707e8"
    ):
        raise ValueError("NÖM Figure 9 checksum mismatch")
    with Image.open(raw) as original:
        img = original.convert("RGB")
    if img.size != (3360, 1803):
        raise ValueError("Unexpected Figure 9 raster dimensions")
    pix = img.load()
    # Top coloured stroke in the plot only, left-to-right for a stable tie break.
    # Grey grid, black/red fitted lines and the legend are excluded.
    peaks = {}
    for y in range(344, 1473):
        for x in range(330, 3235):
            r, g, b = pix[x, y]
            if b >= 135 and b - r >= 65 and b - g >= 20:
                peaks.setdefault("stream_1", (x, y))
            if r >= 175 and 65 <= g <= 195 and r - g >= 60 and g - b >= 35:
                peaks.setdefault("stream_2", (x, y))
        if len(peaks) == 2:
            break
    if len(peaks) != 2:
        raise ValueError("Missing a measured wastewater trace")
    return {
        name: {"first_top_pixel": [x, y], "approx_peak_C": round(60 * (1473 - y) / 1130),
               "approx_plot_day": math.floor(1 + (x - 329) * 30 / (3145 - 329))}
        for name, (x, y) in sorted(peaks.items())
    }


REQUIRED = ("source_temperature", "calibrated_source_flow", "cleaning_net_draw",
            "phase_delivery_target", "all_required_tags_synchronised")


def screen(windows):
    # Each row describes one hydraulic boundary and clock. Do not pool tags
    # from different rows. True means the evidence was published and verified.
    sites = {}
    for row in windows:
        if any(type(row[key]) is not bool for key in REQUIRED):
            raise ValueError("Coverage fields must be true or false")
        missing = [key for key in REQUIRED if not row[key]]
        site = sites.setdefault(row["site"], {"status": "DATA_NOT_READY", "lag_minutes": None,
                                               "windows": {}})
        site["windows"][row["window"]] = missing
        if not missing:
            site["status"] = "READY_FOR_EVENT_ANALYSIS"
    return sites


def results():
    points = json.loads((ROOT / "vhile_points.json").read_bytes())
    # Flood §5.3.2: rounded measured inlet volumes, NOT measured drain flow.
    cip, process, water_kg_m3 = 24, 18, 1000
    return {
        "roros_public_meter_clock": existing_clock(), "roros_vhile": vhile(points),
        "roros_flood_2026_01_05": {
            "reported_approx_CIP_and_process_supply_m3": [cip, process],
            "sum_m3": cip + process,
            "inferred_kg_s_if_all_drained_over_hours": {
                str(h): round((cip + process) * water_kg_m3 / (h * 3600), 3) for h in (18, 24)},
        },
        "noem_fig9_visible_peak": noem(),
        "grade_timing": screen(json.loads((ROOT / "coverage.json").read_bytes())),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    opts = parser.parse_args()
    receipt = results()
    if opts.check:
        if receipt != json.loads((ROOT / "receipt.json").read_bytes()):
            raise SystemExit("Evidence receipt differs")
        print("PASS: HW-04 and NÖM evidence receipt")
    else:
        print(json.dumps(receipt, ensure_ascii=False, indent=2))
