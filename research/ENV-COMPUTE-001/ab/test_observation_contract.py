"""Unit tests use labelled SYNTHETIC fixtures; no real observations are bundled."""
import unittest
from dataclasses import replace
from observation_contract import (Observation, admit, validate, saastamoinen_zhd_m,
                                  pwv_conversion_factor_kg_m2_per_m)


def synthetic():
    return Observation(
        source_id="SYNTHETIC_FIXTURE", variable="air_temperature_2m", value=283.15,
        unit="K", valid_time_utc="2026-01-01T00:00:00Z", support="point; 2 m; 1 hour",
        evidence_kind="SYNTHETIC_TEST", licence="test-only", version="fixture-v1",
        quality="synthetic-valid", uncertainty="synthetic-only", provenance_url="urn:synthetic:test",
        status="UNVERIFIED")


class ContractTests(unittest.TestCase):
    def test_synthetic_metadata_admits_but_never_live(self):
        self.assertEqual(validate(synthetic()), [])
        with self.assertRaisesRegex(ValueError, "synthetic_cannot_be_live"):
            admit(replace(synthetic(), status="LIVE"))

    def test_missing_provenance_unit_quality_uncertainty_rejected(self):
        bad = replace(synthetic(), provenance_url="", unit="", quality="", uncertainty="")
        errs = validate(bad)
        for expected in ("missing:provenance_url", "missing:quality", "missing:uncertainty", "unit:unknown"):
            self.assertIn(expected, errs)

    def test_naive_timestamp_rejected(self):
        self.assertIn("time:not_utc_aware", validate(replace(synthetic(), valid_time_utc="2026-01-01T00:00:00")))

    def test_nonfinite_value_and_unknown_status_rejected(self):
        errs = validate(replace(synthetic(), value=float("nan"), status="MAGIC"))
        self.assertIn("invalid:value", errs)
        self.assertIn("invalid:status", errs)

    def test_estimate_requires_declared_units_and_support(self):
        errs = validate(replace(synthetic(), evidence_kind="CONSTRAINED_ESTIMATE", support="unknown"))
        self.assertIn("support:unknown", errs)

    def test_synthetic_zhd_equation_reference(self):
        # SYNTHETIC inputs: 1000 hPa, latitude 35 degrees, height 0.2 km.
        zhd = saastamoinen_zhd_m(1000.0, 0.6108652382, 0.2)
        self.assertAlmostEqual(zhd, 2.2790, places=3)

    def test_synthetic_pwv_factor_units_and_positive(self):
        factor = pwv_conversion_factor_kg_m2_per_m(270.0)
        self.assertGreater(factor, 0)
        self.assertLess(factor, 200)

    def test_invalid_equation_inputs_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "pressure_must_be_positive"):
            saastamoinen_zhd_m(0, 0.5, 0.2)
        with self.assertRaisesRegex(ValueError, "inputs_must_be_positive"):
            pwv_conversion_factor_kg_m2_per_m(0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
