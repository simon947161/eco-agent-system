"""Offline audit of the Røros open-water meters. Run with Python 3.10+."""
import argparse
import csv
import hashlib
import io
import json
import math
import sys
import zipfile
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MINUTE = timedelta(minutes=1)
FLOW = ("mdot_drain", "mdot_CIP", "mdot_tank")
POWER = ("Hot Water overproduction / preCIP [kW]", "Hot Water CIP [kW]", "Hot Water truck hall [kW]")
BRANCHES = ("combined", "process_CIP", "truck_CIP")
ORDER = ("surplus_first", "draw_first", "same_minute", "surplus_only", "draw_only", "censored")


def checked_files():
    manifest = json.loads((ROOT / "source/manifest.json").read_bytes())
    with zipfile.ZipFile(ROOT / "source/meter_data.zip") as archive:
        if sorted(archive.namelist()) != sorted(manifest):
            raise ValueError("Archive inventory differs")
        for name, meta in manifest.items():
            raw = archive.read(name)
            if len(raw) != meta["bytes"] or hashlib.md5(raw).hexdigest() != meta["md5"]:
                raise ValueError("Source mismatch: " + name)
        return {name: archive.read(name) for name in manifest if name.endswith(".csv")}


def read_csv(files, prefix):
    name, = [n for n in files if n.startswith(prefix)]
    sep = ";" if prefix.startswith("10497515") else ","
    return csv.DictReader(io.StringIO(files[name].decode("utf-8-sig")), delimiter=sep)


def number(value):
    if not value.strip():
        return math.nan
    return float(value.replace(",", "."))


def stamp(t):
    return t.isoformat(timespec="minutes") if t is not None else None


def weekly_time(value):
    return datetime.strptime(value, "%d/%m/%Y %H:%M")


def inputs(files, prefix, columns):
    table = read_csv(files, prefix)
    rows, gaps = [], []
    negatives, nonfinite = Counter(), Counter()
    for raw in table:
        t = weekly_time(raw["timestamp"]) if columns == FLOW else datetime.fromisoformat(raw["timestamp"])
        if t.second or t.microsecond:
            raise ValueError("Unexpected sub-minute timestamp")
        if rows:
            delta = t - rows[-1][0]
            if delta <= timedelta(0):
                raise ValueError("Repeated or out-of-order timestamp")
            if delta != MINUTE:
                gaps.append([stamp(rows[-1][0]), stamp(t), int(delta/MINUTE)-1])
        vals = []
        for key in columns:
            v = number(raw[key])
            if not math.isfinite(v):
                nonfinite[key] += 1
                v = None
            elif v < 0:
                negatives[key] += 1
                v = None
            vals.append(v)
        rows.append((t, *vals))
    info = {"rows":len(rows), "first":stamp(rows[0][0]), "last":stamp(rows[-1][0]),
            "duplicate_or_reversed":0, "gaps_after_before_missing_minutes":gaps,
            "nonfinite_by_column":{k:nonfinite[k] for k in columns},
            "negative_by_column":{k:negatives[k] for k in columns}}
    return rows, info


def classify(start_source, start_draw):
    if start_source is None:
        return "draw_only"
    if start_draw is None:
        return "surplus_only"
    if start_source == start_draw:
        return "same_minute"
    return "surplus_first" if start_source < start_draw else "draw_first"


def scan(rows, threshold, branch="combined", events=None, step=MINUTE, breaks_before=frozenset()):
    counts = Counter()
    outcomes = Counter()
    long_leads = Counter()
    examples = {}
    previous = first = source_on = draw_on = None
    previous_low = left_bounded = False
    first_overlap = None

    def finish(right_bounded):
        nonlocal first, source_on, draw_on
        if first is None:
            return
        order = classify(source_on, draw_on) if left_bounded and right_bounded else "censored"
        outcomes[order] += 1
        lag = (int((draw_on-source_on) / MINUTE)
               if order in ("surplus_first", "draw_first", "same_minute") else None)
        if order in ("surplus_first", "draw_first") and abs(lag) > 15:
            long_leads[order] += 1
        example_key = order + ("_over_15min" if lag is not None and abs(lag) > 15 else "")
        if events is not None or example_key not in examples:
            entry = {"first":stamp(first), "last":stamp(previous), "surplus_on":stamp(source_on),
                     "draw_on":stamp(draw_on), "draw_minus_surplus_min":lag, "outcome":order}
            if events is not None:
                events.append(entry)
            examples.setdefault(example_key, entry)
        first = source_on = draw_on = None

    for t, source, cip, truck in rows:
        if t in breaks_before or (previous is not None and t-previous != step):
            finish(False)
            previous_low = False
        if branch == "combined":
            draw = cip+truck if cip is not None and truck is not None else None
        else:
            draw = cip if branch == "process_CIP" else truck
        if source is None or draw is None:
            finish(False)
            counts["invalid"] += 1
            previous_low = False
        elif source <= threshold and draw <= threshold:
            finish(True)
            counts["both_low"] += 1
            previous_low = True
        else:
            if first is None:
                first, left_bounded = t, previous_low
            if source > threshold and source_on is None:
                source_on = t
            if draw > threshold and draw_on is None:
                draw_on = t
            if source > threshold and draw > threshold:
                counts["both_active"] += 1
                if first_overlap is None:
                    first_overlap = {"t":stamp(t), "source_value":source,"draw_value":draw}
            elif source > threshold:
                counts["source_only"] += 1
            else:
                counts["draw_only"] += 1
            previous_low = False
        previous = t
    finish(False)
    return {"threshold":threshold, "branch":branch,
            "samples":{k:counts[k] for k in ("both_active","source_only","draw_only","both_low","invalid")},
            "episodes":{k:outcomes[k] for k in ORDER},
            "onsets_over_15min_apart":{k:long_leads[k] for k in ("surplus_first","draw_first")},
            "first_overlap":first_overlap, "first_examples_by_outcome":examples}


def week_checks(files, hot, cold, rows):
    cold_rows = read_csv(files, cold)
    fields = ("mdot_HX","t_tur_HX","t_retur_HX","mdot_AC","t_tur_AC","t_retur_AC")
    aligned = 0
    for row, entry in zip(cold_rows, rows, strict=True):
        if weekly_time(row["timestamp"]) != entry[0]:
            raise ValueError("Glycol and hot-water files differ in time")
        if all(math.isfinite(number(row[f])) for f in fields):
            aligned += 1
    # Audit the published mass/heat scaling at the first nonzero observation.
    unit_examples = {}
    for row in read_csv(files, hot):
        for key in FLOW:
            m = number(row[key])
            if key not in unit_examples and m > 0:
                kw = number(row["Qdot_from_" + key])
                unit_examples[key] = {"t":row["timestamp"],"flow_field":m,"derived_kw":kw,
                                      "kw_per_flow_unit":round(kw/m, 6)}
        if len(unit_examples) == len(FLOW):
            break
    return {"finite_same_time_cold_glycol_rows":aligned,
            "source_temp_measured_on_surplus_branch":False,"flow_to_derived_kw_examples":unit_examples}


def quarter_hour_check(rows):
    # Independent resolution check. Exclude constant channels, missing samples
    # and incomplete blocks when comparing to a straight line between endpoints.
    varying = linear = 0
    for i in range(0, len(rows)-15, 15):
        block = rows[i:i+16]
        for channel in (1, 2, 3):
            series = [r[channel] for r in block]
            if None in series or max(series) == min(series):
                continue
            varying += 1
            if all(math.isclose(v, series[0]+j*(series[-1]-series[0])/15,
                                rel_tol=1e-7, abs_tol=1e-6) for j, v in enumerate(series)):
                linear += 1
    anchors = [r for r in rows if r[0].minute % 15 == 0]
    # A discarded invalid minute must still interrupt the surrounding episode.
    breaks = {r[0] + (15-r[0].minute % 15)*MINUTE for r in rows
              if r[0].minute % 15 and None in r[1:]}
    return {"varying_channel_blocks":varying, "linear_channel_blocks":linear,
            "quarter_hour_samples":len(anchors),
            "anchor_sweeps":[scan(anchors, threshold, step=15*MINUTE, breaks_before=breaks)
                             for threshold in (0,100)]}


def calculate():
    files = checked_files()
    receipt = {"case":"Rørosmeieriet, Røros, Norway", "protocol_commit":"ae1f827dfdfe6d08f5a7e9333d4da8984fd58d02",
               "dated_source_temperature_and_net_CIP_timing":"DATA_NOT_READY",
               "qualified_heat_lead_min":None, "qualified_surplus_kwh":None, "windows":{}}
    ledger = []
    for label, prefix, cold in (("2023_winter","10497515/05_","10497515/03_"),
                                ("2023_summer","10497515/06_","10497515/04_"),
                                ("2024","22877098/02_",None)):
        cols = FLOW if cold else POWER
        thresholds = (0,100) if cold else (10,1,5,25)
        rows, clock = inputs(files, prefix, cols)
        details = []
        primary = scan(rows, thresholds[0], events=details if cold else None)
        ledger.extend(dict(window=label, **entry) for entry in details)
        result = {"clock":clock,"primary":primary,
                  "sensitivity":[scan(rows, th) for th in thresholds[1:]],
                  "branch_comparisons":[scan(rows, thresholds[0], b) for b in BRANCHES[1:]]}
        if cold:
            result["meters"] = week_checks(files, prefix, cold, rows)
            result["resolution_audit"] = quarter_hour_check(rows)
        receipt["windows"][label] = result
    return receipt, ledger


def outputs():
    receipt, ledger = calculate()
    table = io.StringIO(newline="")
    writer = csv.DictWriter(table, fieldnames=list(ledger[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(ledger)
    return {"receipt.json":(json.dumps(receipt, ensure_ascii=False, indent=2, allow_nan=False)+"\n").encode(),
            "flow_events.csv":table.getvalue().encode()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, data in outputs().items():
        if args.write:
            (ROOT/name).write_bytes(data)
        elif data != (ROOT/name).read_bytes():
            sys.exit("FAIL: " + name)
    print("PASS: " + ("wrote" if args.write else "byte-identical") + " receipt and event table")
