"""P0 dimensional arithmetic only; illustrative boundary, no physical model."""
import argparse
import json
from decimal import Decimal as D
from pathlib import Path

def calculate():
    area = D("5.101e14")
    energy_rate = D("18.4e12")
    eei = D("1.04")
    flux = energy_rate / area
    equivalent_tw = eei * area / D("1e12")
    percent = energy_rate / (eei * area) * 100
    assert abs(flux * area - energy_rate) < D("0.00001")
    assert equivalent_tw == D("530.504")
    return {
        "scope": "ILLUSTRATIVE_DIMENSIONAL_ARITHMETIC_NOT_ATTRIBUTION",
        "area_m2_assumed": str(area),
        "energy_rate_W_illustrative": str(energy_rate),
        "eei_W_m2_source_S09": str(eei),
        "illustrative_flux_W_m2": str(flux),
        "eei_equivalent_TW": str(equivalent_tw),
        "ratio_percent_not_attribution": str(percent),
        "checks": {"unit_roundtrip": "PASS", "eei_conversion": "PASS"},
        "physical_model_runs": 0,
        "interpretation": "Different inventories and boundaries; never infer warming attribution or add them without a boundary ledger."
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = calculate()
    args.output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "checks": 2, "physical_model_runs": 0}))
