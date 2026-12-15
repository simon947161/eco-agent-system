"""Offline AI-WATER-001 reconciliation. Python 3 standard library, no site inputs."""
import csv
import json
from math import isclose
from pathlib import Path

HERE = Path(__file__).resolve().parent


def tower(makeup_gl_year, cycles, drift_ml_day=0):
    """Steady conservative tracer, no leaks, drift at circulating concentration."""
    if cycles <= 1 or makeup_gl_year < 0 or drift_ml_day < 0:
        raise ValueError("Invalid tower inputs")
    makeup = makeup_gl_year * 1000 / 365
    liquid = makeup / cycles
    if drift_ml_day > liquid:
        raise ValueError("Drift exceeds all liquid losses")
    return {
        "makeup_ML_d": makeup,
        "evaporation_ML_d": makeup - liquid,
        "drift_ML_d": drift_ml_day,
        "blowdown_ML_d": liquid - drift_ml_day,
        "blowdown_L_s_average": (liquid - drift_ml_day) * 1e6 / 86400,
        "blowdown_pct_makeup": 100 * (liquid - drift_ml_day) / makeup if makeup else None,
    }


def pulse(volume_kl, hours, concentration_mg_l):
    """One synthetic batch. None propagates where a lab result is missing."""
    if volume_kl < 0 or hours <= 0 or (concentration_mg_l is not None and concentration_mg_l < 0):
        raise ValueError("Invalid batch inputs")
    mass = None if concentration_mg_l is None else volume_kl * concentration_mg_l / 1000
    return {
        "volume_kL": volume_kl,
        "duration_h": hours,
        "equivalent_mg_L": concentration_mg_l,
        "event_mean_L_s": volume_kl / (3.6 * hours),
        "kg_batch": mass,
        "kg_h_mean": None if mass is None else mass / hours,
        "peak_L_s": None,
    }


def reconcile():
    # Inputs as reported in #198. No UTS file or facility readings are assumed.
    makeup_gl_year = 19.4
    cycles = 3
    reported_blowdown = 17.8
    base = tower(makeup_gl_year, cycles)
    # Independent heat check: 1 GW thermal, constant latent-only rejection for 365 days.
    energy_gj = 1 * 86400 * 365
    evaporation_gl = energy_gj / (2.44 * 1e6)  # 2.44 MJ/kg and 1 kg/L
    return {
        "scenario_only": base,
        "difference_from_17_8_ML_d": base["blowdown_ML_d"] - reported_blowdown,
        "implied_makeup_at_17_8_GL_y": reported_blowdown * cycles * 365 / 1000,
        "implied_CoC_at_17_8": base["makeup_ML_d"] / reported_blowdown,
        "one_GW_thermal_check": {
            "latent_GL_y": evaporation_gl,
            "makeup_GL_y": evaporation_gl * cycles / (cycles - 1),
            "blowdown_ML_d": evaporation_gl * 1000 / 365 / (cycles - 1),
        },
        "synthetic_conservative_tracer_kg_d": {
            "in_at_100_mg_L": base["makeup_ML_d"] * 100,
            "out_at_300_mg_L": base["blowdown_ML_d"] * 300,
        },
        "synthetic_only": {
            "commissioning": pulse(100, 2, 20),
            "lay_up_drain": pulse(10, 0.25, 200),
            "unknown_concentration": pulse(10, 0.25, None),
        },
    }


def check(result):
    for cycles in (3, 10 / 3, 4):
        row = tower(19.4, cycles)
        assert isclose(row["makeup_ML_d"], row["evaporation_ML_d"] + row["blowdown_ML_d"])
        assert isclose(row["blowdown_pct_makeup"], 100 / cycles)
    assert isclose(result["scenario_only"]["blowdown_ML_d"], 19400 / 1095)
    assert round(result["one_GW_thermal_check"]["blowdown_ML_d"], 1) == 17.7
    masses = result["synthetic_conservative_tracer_kg_d"]
    assert isclose(masses["in_at_100_mg_L"], masses["out_at_300_mg_L"])
    events = result["synthetic_only"]
    assert events["commissioning"]["kg_batch"] == events["lay_up_drain"]["kg_batch"] == 2
    assert events["lay_up_drain"]["kg_h_mean"] == 8
    assert events["unknown_concentration"]["kg_batch"] is None
    with (HERE / "sources.csv").open(encoding="utf-8", newline="") as source_file:
        sources = list(csv.DictReader(source_file))
    ids = {s["id"] for s in sources}
    assert len(ids) == len(sources)
    with (HERE / "passport.csv").open(encoding="utf-8", newline="") as passport:
        rows = list(csv.DictReader(passport))
    for row in rows:
        assert set(row["sources"].split()) <= ids
        assert row["measured"] == row["actual_receiver"] == "UNKNOWN"
        assert row["site_acceptance"] == "UNKNOWN"
        assert None not in row and all(row.values())
    assert {r["case"] for r in rows} == {"S4", "Julius", "Mamre", "Reference"}
    task = json.loads((HERE / "api_task.json").read_text(encoding="utf-8"))
    assert task["enabled"] is False and task["human_approval_required"] is True
    assert task["max_paid_AUD"] == task["max_calls"] == 0


if __name__ == "__main__":
    result = reconcile()
    check(result)
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
