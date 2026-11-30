"""Reproduce the Ennstal public evidence checks; no network or model solver."""
import argparse
import csv
import hashlib
import io
import json
import sys
from decimal import Decimal
from pathlib import Path

from PIL import Image
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
TRANSIENT = "10286918/02_Transient_operation_simulation_and_experiment.csv"
STEADY = "7405056/03_Steady_operation_simulation_and_experiment.csv"
SPEED = "7405056/07_Transient_Operation_simulation_and_experiments.csv"
# Left/right 24-hour axis; zero/reference ordinate and its value; reported
# maximum measurement uncertainty (kW); central measured trace color.
AXES = {
    "fig05": ("cip1_kw", 104, 1944, 425, 9, 700, 20, (5, 113, 176)),
    "fig06": ("hp_output_kw", 108, 994, 349, 9, 600, 16, (202, 0, 32)),
    "fig10": ("acid_inventory_m3", 103, 1851, 329, 9, 18, None, (202, 0, 32)),
}
FIG_HASHES = {
    "fig05": "c2ce36be70b70e6fb3520f9ec0987bd241099747cf111f90a35be019e325cdac",
    "fig06": "a9987a861f172f4007b5ee81995d68924f9bc542dc6475d55e48778fe047ff48",
    "fig10": "034b60e5a9b34279998c3501737eb16ef558858e61e8bb3191d557a56dc8aeb0",
}
TIME_ERROR_H = 0.06
VERTICAL_ERROR_PX = 4
THRESHOLD_KW = 50


def read_inputs():
    hashes = json.loads((ROOT / "zenodo_md5.json").read_bytes())
    tables = {}
    for name, expected in hashes.items():
        raw = (SOURCE / name).read_bytes()
        if hashlib.md5(raw).hexdigest() != expected:
            raise ValueError(f"Publisher checksum failed for {name}")
        if name.endswith(".csv"):
            header, units, *rows = csv.reader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";")
            tables[name] = (header, units, rows)
    return tables


def values(table, key, unit):
    header, units, rows = table
    i = header.index(key)
    if units[i] != unit:
        raise ValueError(f"{key} unit changed")
    sequence = [Decimal(row[i].replace(",", ".")) for row in rows]
    if not all(v.is_finite() for v in sequence):
        raise ValueError(f"Missing or non-finite {key}")
    return sequence


def span(seq):
    return [float(min(seq)), float(max(seq))]


def workbook_conditions():
    path = SOURCE / "14802917/01_DATA_Boundary_Conditions_and_meas_vs_sim_eval.xlsx"
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        conditions = iter(workbook["Boundary_Conditions"].values)
        headings = next(conditions)
        if next(conditions)[0] != "OP-Nr.":
            raise ValueError("Boundary conditions index changed")
        points = [r for r in conditions if type(r[0]) is int]
        results = iter(workbook["Results_Meas_vs_UA_vs_Lorenz"].values)
        next(results)
        if next(results)[0] != "OP-Nr." or [r[0] for r in results if type(r[0]) is int] != [r[0] for r in points]:
            raise ValueError("Operating points in the two sheets do not align")
        return {"index": "OP-Nr.", "operating_points": len(points), "common_time_axis": None,
                "chiller_cold_water_flow_m3_h": span([r[headings.index("VdotCH,SO")] for r in points])}
    finally:
        workbook.close()


def measured_tables(tables):
    tr = tables[TRANSIENT]
    times = values(tr, "Time", "s")
    power = values(tr, "Q_dot_SI_exp", "kW")
    if len(times) < 2 or times[0] != 0 or any(b - a != 5 for a, b in zip(times, times[1:])):
        raise ValueError("Five-second experimental series is not continuous")
    # Endpoint trapezoids over covered intervals only.
    energy = sum((a+b)*5/2 for a, b in zip(power, power[1:])) / 3600
    speed_times = values(tables[SPEED], "Time", "s")
    return {
        "counts_by_file": {name: len(tbl[2]) for name, tbl in sorted(tables.items())},
        "standalone_operating_points_14802917": workbook_conditions(),
        "transient_experiment_10286918": {
            "first_last_s": span(times), "step_s": 5, "intervals": len(times)-1,
            "hp_output_kw": span(power), "hp_output_kwh_trapezoids": round(float(energy), 3),
            "cip_heating_loop_inlet_c": span(values(tr, "t_CIP_in_exp", "C")),
            "tes_level_2_c": span(values(tr, "t_CIP_stor_2_exp", "C")),
            "tes_level_3_c": span(values(tr, "t_CIP_stor_3_exp", "C")),
        },
        "standalone_steady_points_7405056": {
            key: span(values(tables[STEADY], key, unit)) for key, unit in
            [("t_CH,SO,in", "C"), ("t_CH,SO,out", "C"), ("V_dot_CH,SO,in", "m^3/h"),
             ("V_dot_HP,SI,DESUP,in", "m^3/h"), ("p_CH,2", "bar"), ("Q_dot_h,HP,exp", "kW")]},
        "separate_mixed_transient_7405056": {
            "rows": len(speed_times), "unique_relative_times": len(set(speed_times)),
            "repeated_time_rows": len(speed_times) - len(set(speed_times)), "first_last_s": span(speed_times)},
        "simulation_only_files": sorted(n for n in tables if n.startswith(("7627820/", "7405056/09_", "7405056/11_"))),
    }


def figure_points():
    images = {}
    for fig, sha in FIG_HASHES.items():
        raw = (SOURCE / "2026" / (fig + ".png")).read_bytes()
        if hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError(f"Published figure differs: {fig}")
        with Image.open(io.BytesIO(raw)) as image:
            images[fig] = image.convert("RGB")
    points = {}
    with (ROOT / "measured_points.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            name, fig = row["id"], row["figure"]
            role, left, right, zero, top, full_scale, meter_error, color = AXES[fig]
            x, y = int(row["x_px"]), int(row["y_px"])
            if role != row["series"] or name in points or not (left <= x <= right and top <= y <= zero):
                raise ValueError("Invalid plot annotation: " + name)
            pixel = images[fig].getpixel((x, y))
            if max(abs(a-b) for a, b in zip(pixel, color)) > 28:
                raise ValueError("Annotation not on the selected trace: " + name)
            h = (x-left)*24/(right-left)
            ratio = full_scale/(zero-top)
            value = (zero-y)*ratio
            error = VERTICAL_ERROR_PX*ratio + (meter_error or 0)
            points[name] = {"series": role, "h": h, "value": value,
                            "lower": value-error, "upper": value+error}
    return points


def transition(lo, hi, threshold):
    if lo["series"] != hi["series"] or not lo["upper"] < threshold < hi["lower"] or lo["h"] >= hi["h"]:
        raise ValueError("Reading bands do not bracket a discernible rise")
    return [lo["h"] - TIME_ERROR_H, hi["h"] + TIME_ERROR_H]


def compare(hp, cip):
    if hp[1] < cip[0]:
        return "HP_OUTPUT_FIRST"
    if cip[1] < hp[0]:
        return "CIP1_HEAT_RECEIPT_FIRST"
    return "ONSET_UNRESOLVED"


def chart_results(points, threshold=THRESHOLD_KW):
    results = {}
    for event in ("noon", "afternoon"):
        hp = transition(points[event+"_hp_low"], points[event+"_hp_high"], threshold)
        cip = transition(points[event+"_cip_low"], points[event+"_cip_high"], threshold)
        results[event] = {"hp_rise_h": hp, "cip1_rise_h": cip, "order": compare(hp, cip)}
    hp, cip = points["overlap_hp"], points["overlap_cip"]
    if abs(hp["h"] - cip["h"]) > TIME_ERROR_H or min(hp["lower"], cip["lower"]) <= threshold:
        raise ValueError("Selected positive traces do not coincide at chart resolution")
    start, end = points["acid_start"], points["acid_end"]
    during = [points["acid_window_hp"], points["acid_window_cip"]]
    if (abs(during[0]["h"] - during[1]["h"]) > TIME_ERROR_H
            or not all(start["h"] + 2*TIME_ERROR_H < p["h"] < end["h"] - 2*TIME_ERROR_H
                       and p["lower"] > threshold for p in during)):
        raise ValueError("Heat delivery not corroborated inside the acid inventory window")
    return {"threshold_kw": threshold, "reading_time_error_h": TIME_ERROR_H,
            "vertical_reading_error_px": VERTICAL_ERROR_PX,
            "points": points, "bracketed_rises": results,
            "overlap_at_chart_resolution_h": (hp["h"] + cip["h"]) / 2,
            "both_hot_side_meters_above_threshold_within_inventory_window_h": sum(p["h"] for p in during)/2,
            "acid_net_inventory_change_m3": end["value"]-start["value"],
            "inventory_change_reading_only_bounds_m3": [end["lower"]-start["upper"], end["upper"]-start["lower"]]}


def rounded(obj):
    if isinstance(obj, float):
        return round(obj, 4)
    if isinstance(obj, dict):
        return {k: rounded(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [rounded(v) for v in obj]
    return obj


def calculate():
    tables = read_inputs()
    points = figure_points()
    # Same-day measured heat deliveries in Table 2; HP output in Table 3.
    deliveries = [1059, 1465, 592]
    hp_kwh = 3168
    return rounded({"site": "Ennstal Milch KG, Stainach, Austria / ENOUGH Demo 3",
                    "protocol_sha": "161c0c857b32fbf54434785f1fa48ad7cd99faa7",
                    "zenodo": measured_tables(tables), "same_day_2026_paper": chart_results(points),
                    "published_day_kwh": {"cip1_cip2_cheese": deliveries, "total_delivered": sum(deliveries),
                                          "hp_output": hp_kwh, "output_minus_delivered": hp_kwh-sum(deliveries)},
                    "available_source_vs_net_cleaning_draw": "DATA_NOT_READY",
                    "raw_source_to_net_draw_paired_events": None, "allocable_source_heat_kwh": None,
                    "raw_source_to_net_draw_lag_hours": None, "net_water_draw_m3": None})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    payload = (json.dumps(calculate(), indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()
    if args.check:
        if (ROOT / "receipt.json").read_bytes() != payload:
            raise SystemExit("FAIL: receipt differs")
        print("PASS: byte-identical Ennstal receipt")
    else:
        sys.stdout.buffer.write(payload)
