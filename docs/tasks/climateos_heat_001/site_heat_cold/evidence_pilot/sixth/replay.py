"""Replay two published observations from local source files. No network reads."""
import argparse
import csv
import hashlib
import json
import math
from datetime import datetime
from itertools import pairwise
from pathlib import Path

from lxml import html
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
CEC_SHA = "918201e68db99162573c02909544779c25e56839e69071baa76ea05e2b1d9ae8"
DOE_SHA = "ad7f65dd0aaf54a19f0891e961387842f98726c33e4ace9252e64e085e07324b"
SUPPLY = ("supply_pre_rinse", "supply_caustic", "supply_acid", "supply_clean_water")
RETURN = ("return_caustic", "return_acid", "return_recovery_water", "return_drain")
IDENTITY = ("process_id", "object_id", "pipeline", "phase")
REQUIRED = set(IDENTITY + SUPPLY + RETURN + (
    "timestamp", "supply_pump", "supply_flow", "return_flow", "return_temperature",
    "tank_temperature_pre_rinse"
))


def checked_pdf(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Different PDF edition: {path}")
    return PdfReader(path)


def article_rows(path):
    for table in html.parse(str(path)).xpath("//table"):
        headers = [c.text_content().strip() for c in table.xpath("./thead/tr[1]/th")]
        if not REQUIRED.issubset(headers):
            continue
        rows = []
        for tr in table.xpath("./tbody/tr"):
            cells = [c.text_content().strip() for c in tr.xpath("./td|./th")]
            rows.append(dict(zip(headers, cells, strict=True)))
        return rows
    raise ValueError("Published sample with the required columns was not found")


def is_on(row, valve):
    return {"True": True, "False": False}[row[valve]]


def exclusive(row, target, valves):
    return all(is_on(row, valve) == (valve == target) for valve in valves)


def measurement(row, key):
    value = float(row[key])
    if not math.isfinite(value):
        raise ValueError(f"Invalid reading: {key}")
    return value


def rinse_window(rows):
    if len(rows) < 2 or len({tuple(row[k] for k in IDENTITY) for row in rows}) != 1:
        raise ValueError("Expected a single process, object, line and phase")
    times = [datetime.fromisoformat(row["timestamp"]) for row in rows]
    steps = [(b - a).total_seconds() for a, b in pairwise(times)]
    if min(steps) <= 0:
        raise ValueError("Duplicate or reversed timestamp")
    for row in rows:
        if any(row[valve] not in {"True", "False"} for valve in SUPPLY + RETURN + ("supply_pump",)):
            raise ValueError("Unknown published valve or pump state")
    returns = [measurement(row, "return_flow") for row in rows]
    temperatures = [measurement(row, "return_temperature") for row in rows]
    tank = [measurement(row, "tank_temperature_pre_rinse") for row in rows]
    delta = [t - ref for t, ref in zip(temperatures, tank, strict=True)]
    projection = [{key: row[key] for key in sorted(REQUIRED)} for row in rows]
    canonical = json.dumps(projection, sort_keys=True, separators=(",", ":")).encode("utf-8")
    drain = [q > 0 and exclusive(row, "return_drain", RETURN)
             for row, q in zip(rows, returns, strict=True)]
    pumped = [measurement(row, "supply_flow") > 0 and is_on(row, "supply_pump") for row in rows]
    pre = [p and exclusive(row, "supply_pre_rinse", SUPPLY)
           for p, row in zip(pumped, rows, strict=True)]
    clean = [p and exclusive(row, "supply_clean_water", SUPPLY)
             for p, row in zip(pumped, rows, strict=True)]
    intervals = [i for i, seconds in enumerate(steps)
                 if seconds == 2 and drain[i] and drain[i + 1]]
    volumes = {i: steps[i] * (returns[i] + returns[i + 1]) / (2 * 3600) for i in intervals}
    return {
        **{key: rows[0][key] for key in IDENTITY},
        "article_used_cells_SHA256": hashlib.sha256(canonical).hexdigest(),
        "start_as_published": rows[0]["timestamp"], "end_as_published": rows[-1]["timestamp"],
        "sample_count": len(rows), "elapsed_s": sum(steps), "sample_steps_s": steps,
        "return_temperature_range_C": [min(temperatures), max(temperatures)],
        "recovery_tank_temperature_range_C": [min(tank), max(tank)],
        "return_minus_recovery_tank_range_K": [round(min(delta), 3), round(max(delta), 3)],
        "return_flow_range_L_h": [min(returns), max(returns)],
        "exclusive_drain_positive_samples": sum(drain),
        "exclusive_pre_rinse_and_drain_samples": sum(a and b for a, b in zip(pre, drain)),
        "exclusive_clean_water_supply_samples": sum(clean),
        "integrated_intervals": len(intervals), "integrated_duration_s": sum(steps[i] for i in intervals),
        "interval_return_estimates_L": [round(volumes[i], 6) if i in volumes else None
                                        for i in range(len(steps))],
        "estimated_return_volume_on_drain_route_L": round(sum(volumes.values()), 3) if intervals else None,
    }


def brewery(cec_path, doe_path):
    cec = checked_pdf(cec_path, CEC_SHA)
    doe = checked_pdf(doe_path, DOE_SHA)
    document_names = ("Measurement and Verification Report", "Installation and Instrumentation Plan",
                      "Site Requirements and Layout Plan", "Diagnostic Software Report")
    inventory = " ".join(cec.pages[51].extract_text().split())
    if not all(name in inventory for name in document_names):
        raise ValueError("CEC deliverable list differs")
    attachments = sorted(cec.attachments)
    if any(not name.endswith(".html") for name in attachments):
        raise ValueError("Recheck CEC attachments")

    # Native JPEG in DOE slide 14. Pixel centers read from the fixed edition.
    # The rightmost purple points share one x column and have distinct y centers.
    chart = doe.pages[13].images["/Im3"].image.convert("RGB")
    if chart.size != (858, 387):
        raise ValueError("Different durability chart")
    xs = [142, 274, 396, 528, 654]
    marks = {
        (5, 2): ([43, 67, 59, 86, 67], lambda r, g, b: r > g + 30 and g > b + 18),
        (2.9, 2): ([131, 140, 136, 136, 131], lambda r, g, b: min(r, b) > g + 30),
        (5, 1): ([185, 185, 186, 185, 185], lambda r, g, b: max(g, b) < 130 and min(g, b) > r + 15),
        (2.9, 1): ([228, 228, 229, 229, 227], lambda r, g, b: b > 130 and g > r + 30),
    }
    regimes = []
    for (hot, cold), (ys, color_matches) in marks.items():
        coords = list(zip(xs, ys, strict=True))
        if (hot, cold) == (2.9, 2):
            coords.append((654, 140))
        for x, y in coords:
            if not any(color_matches(*chart.getpixel((x, yp))) for yp in range(y - 1, y + 2)):
                raise ValueError(f"Flow regime color disagrees at {(x, y)}")
        # 0 kW at y=337, 40 kW at y=12. Round to 0.1; graphical tolerance +/-0.4 kW.
        power = [(337 - y) * 40 / 325 for _, y in coords]
        regimes.append({"hot_gpm": hot, "cold_gpm": cold,
                        "approx_power_range_kW": [round(min(power), 1), round(max(power), 1)]})
    with (HERE.parent / "fifth" / "old_caz.csv").open(encoding="utf-8") as source:
        table = list(csv.DictReader(source))
    matched = sum((float(r["hot_us_gpm"]), float(r["cold_us_gpm"])) in marks for r in table)
    return {"CEC_PDF_SHA256": CEC_SHA, "DOE_PDF_SHA256": DOE_SHA,
            "CEC_embedded_files": attachments, "CEC_listed_requestable_reports": list(document_names),
            "table4_operating_points": len(table), "also_in_plot_by_flow_setting_only": matched,
            "DOE_plot_x_clusters": len(xs), "approx_plot_reading_tolerance_kW": 0.4,
            "DOE_durability_regimes": regimes}


def unpaired(missing):
    if not missing:
        raise ValueError("All documentary gates filled: assess observed events separately")
    return {"missing_for_pairing": missing, "admissible_pairs_in_reviewed_material": 0,
            "qualified_heat_first": "DATA_NOT_READY", "qualified_heat_overlaps_draw": "DATA_NOT_READY",
            "cleaning_draw_first": "DATA_NOT_READY", "lead_seconds": None, "overlap_seconds": None}


def run(cec, doe, article):
    return {"old_caz": {**brewery(cec, doe), **unpaired([
        "timestamped PLC export and Table 4 run map", "hot-side meter calibration",
        "cleaning-end net draw and delivery temperature", "timed stage-specific minimum delivery temperatures"
    ])}, "rinse_over_run": {**rinse_window(article_rows(article)), **unpaired([
        "calibrated proven available source at a deliverable recovery point",
        "stage-specific minimum and measured delivery temperature",
        "metered net draw, routing and storage balance", "bounded event onsets and delivery clock alignment"
    ])}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("cec", "doe", "article"):
        cli.add_argument(name, type=Path)
    cli.add_argument("--check", action="store_true", help="Compare with the versioned receipt")
    args = cli.parse_args()
    result = run(args.cec, args.doe, args.article)
    if args.check:
        if result != json.loads((HERE / "receipt.json").read_bytes()):
            raise SystemExit("FAIL: source replay differs from receipt")
        print("PASS: published sampling window, valve routing, graph, inventory and receipt")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
