"""Verify Zenodo v1's complete numeric release and count time-matched evidence offline."""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "source"
sys.path.insert(0, str(HERE.parent))
import replay as meters

README, MISC, MONTH, DAY, HOUR = (
    "00_README_file.txt", "01_misc_data.txt", "02_SEC_monthly_data.txt",
    "03_daily_energy_data.txt", "04_hourly_energy_data.txt",
)
PUBLISHER_MD5 = {
    README: "2521e433cfec94060c94e286eb171688", MISC: "4b425b2d071f23ab5f37f2172d25899d",
    MONTH: "66cbb3ba07e895456d9147143e19af49", DAY: "fcc3c636c1f559c59053f5fa2c4446ec",
    HOUR: "0efd66fb0300e1c2bc9554ad0a831913",
}
# Closed dictionary, reviewed against the publisher's README and field units.
# Keep utility power, total energy, weather and water-side instruments distinct.
COLUMN_ROLES = {
    MISC: {"variable": "metric", "subvariable": "section", "period": "period",
           "unit": "unit", "value": "aggregate_value"},
    MONTH: {"production_volume(tonnes)": "production", "fillet_share(-)": "product_mix",
            "SEC(kWh/tonnes)": "specific_electricity", "TEC(kWh)": "plant_electricity"},
    DAY: {"date (dd.mm.yyyy)": "date", "TEC_daily (MWh)": "plant_electricity",
          "temperature_type": "ambient_flag", "avg_ambient_temperature (°C)": "ambient_temp",
          "load_elboiler_relative (-)": "relative_boiler_electricity"},
    HOUR: {"date (dd.mm.yyyy)": "date", "time (hh:mm)": "clock",
           "ref_sys_1 (kW)": "refrigeration_electric_kw", "el_boiler (kW)": "boiler_electric_kw"},
}
VARIABLES = {"sec_annual", "average_monthly_production_normalised", "product_category",
             "peak_power", "power_consumption_by_section", "monthly_production_relative"}
SOURCE_SIDE = ("recovery_flow", "recovery_hot_temp", "recovery_cold_temp")
DRAW_SIDE = ("hot_water_draw", "mains_inlet_temp", "draw_delivery_or_target_temp")
AUX = ("source_heat_meter", "source_grade", "existing_uses_and_bypass", "interlogger_alignment")


def read_pinned(name):
    raw = (SOURCE / name).read_bytes()
    if hashlib.md5(raw).hexdigest() != PUBLISHER_MD5[name]:
        raise ValueError("Publisher checksum differs: " + name)
    return raw


def records(name, raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="\t")
    if not reader.fieldnames:
        raise ValueError("Missing header: " + name)
    reader.fieldnames = [field.strip() for field in reader.fieldnames]
    if reader.fieldnames != list(COLUMN_ROLES[name]):
        raise ValueError("Unreviewed schema: " + name)
    rows = list(reader)
    if any(None in row or None in row.values() for row in rows):
        raise ValueError("Ragged table: " + name)
    return rows


def same_clock_coverage(observed, window):
    def common(*roles):
        return window.intersection(*(observed.get(role, set()) for role in roles))

    source = common(*SOURCE_SIDE) | common("source_heat_meter", "source_grade")
    demand = common(*DRAW_SIDE)
    both = source & demand & common("existing_uses_and_bypass", "interlogger_alignment")
    return {
        "hours_by_required_channel": {k: len(common(k)) for k in (*SOURCE_SIDE, *DRAW_SIDE, *AUX)},
        "source_calorimetry_with_grade_hours": len(source),
        "hot_water_demand_hours": len(demand),
        "source_and_demand_hours_before_allocation_and_clock_checks": len(source & demand),
        "qualified_pair_hours": len(both),
        "hours_with_both_electric_meters": len(common("refrigeration_electric_kw", "boiler_electric_kw")),
    }


def audit():
    readme = read_pinned(README)
    listed = re.findall(r"(?m)^(\d{2}_[^\r\n]+?\.(?:txt|png))\r?$", readme.decode(), re.I)
    tables = [file for file in listed if file.endswith(".txt")]
    figures = [file for file in listed if file.lower().endswith(".png")]
    if tables != list(COLUMN_ROLES) or len(listed) != 14 or len(set(figures)) != 10:
        raise ValueError("Review the release inventory")
    profiles, observed = {}, defaultdict(set)
    for name in tables:
        raw = read_pinned(name)
        rows = records(name, raw)
        profile = {"md5": PUBLISHER_MD5[name], "sha256": hashlib.sha256(raw).hexdigest(),
                   "rows": len(rows), "field_roles": COLUMN_ROLES[name]}
        profiles[name] = profile
        if name == MISC:
            kinds = Counter(row["variable"] for row in rows)
            if set(kinds) != VARIABLES:
                raise ValueError("Unreviewed long-table variable")
            profile["variable_counts"] = dict(sorted(kinds.items()))
            profile["annual_sec_period_labels_in_file_order"] = [
                row["period"] for row in rows if row["variable"] == "sec_annual"]
        elif name == DAY:
            days = [datetime.strptime(row["date (dd.mm.yyyy)"], "%d.%m.%Y").date() for row in rows]
            profile["unique_dates"] = len(set(days))
            profile["date_range"] = [str(min(days)), str(max(days))]
        elif name == HOUR:
            stamps = [stamp for stamp, _, _ in meters.parse(raw)]
            window = set(stamps)
            for stamp, row in zip(stamps, rows, strict=True):
                for column, role in COLUMN_ROLES[HOUR].items():
                    if row[column].strip():
                        observed[role].add(stamp)
            profile["source_clock_range"] = [s.isoformat(timespec="minutes") for s in (stamps[0], stamps[-1])]
    coverage = same_clock_coverage(observed, window)
    if coverage["qualified_pair_hours"]:
        raise ValueError("Thermal pairs found; apply the event protocol before publishing a verdict")
    return {"release": "10.5281/zenodo.6563580 v1", "readme_md5": PUBLISHER_MD5[README],
            "preregistered_commit": "eaf69e5a7cd55127542bc1ec9cadf334967ceb64",
            "release_files_including_readme": 1 + len(listed), "numeric_tables": profiles,
            "illustrations_as_named_in_readme": figures, "target_hours": len(window),
            "thermal_coverage": coverage, "verdict": "DATA_NOT_READY",
            "matched_event_count": None, "leading_duration_hours": None, "surplus_heat_kwh": None}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare output with the reviewed receipt")
    args = parser.parse_args()
    output = (json.dumps(audit(), ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
    if args.check:
        if (HERE / "receipt.json").read_bytes() != output:
            raise SystemExit("FAIL: receipt differs")
        print("PASS: byte-identical thermal evidence receipt")
    else:
        sys.stdout.buffer.write(output)
