"""Offline checks of file admission, field meaning and exact timestamp coverage."""
import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import audit


class ThermalEvidenceChecks(unittest.TestCase):
    def test_all_data_files_match_published_hashes_and_raw_line_counts(self):
        result = audit.audit()
        self.assertEqual(result["release_files_including_readme"], 15)
        for name, profile in result["numeric_tables"].items():
            raw = (audit.SOURCE / name).read_bytes()
            self.assertEqual(hashlib.md5(raw).hexdigest(), audit.PUBLISHER_MD5[name])
            self.assertEqual(profile["rows"], len(raw.splitlines()) - 1)
        self.assertEqual([p["rows"] for p in result["numeric_tables"].values()], [62, 46, 365, 240])

    def test_changed_source_is_rejected(self):
        with patch.object(Path, "read_bytes", return_value=b"changed"):
            with self.assertRaisesRegex(ValueError, "checksum"):
                audit.read_pinned(audit.HOUR)

    def test_unreviewed_column_is_rejected(self):
        raw = audit.read_pinned(audit.HOUR).replace(b"el_boiler (kW)", b"hot_water (kW)")
        with self.assertRaisesRegex(ValueError, "schema"):
            audit.records(audit.HOUR, raw)

    def test_power_and_weather_are_not_thermal_flow_or_draw(self):
        slots = {0, 1, 2}
        observed = dict.fromkeys(("ambient_temp", "refrigeration_electric_kw", "boiler_electric_kw"), slots)
        coverage = audit.same_clock_coverage(observed, slots)
        self.assertEqual(coverage["hours_with_both_electric_meters"], 3)
        self.assertEqual(sum(coverage["hours_by_required_channel"].values()), 0)
        self.assertEqual(coverage["qualified_pair_hours"], 0)

    def test_two_complete_sides_in_different_intervals_never_match(self):
        observed = dict.fromkeys(audit.SOURCE_SIDE, {0})
        observed.update(dict.fromkeys(audit.DRAW_SIDE, {1}))
        coverage = audit.same_clock_coverage(observed, {0, 1})
        self.assertEqual(coverage["source_calorimetry_with_grade_hours"], 1)
        self.assertEqual(coverage["hot_water_demand_hours"], 1)
        self.assertEqual(coverage["source_and_demand_hours_before_allocation_and_clock_checks"], 0)

    def test_calorimeter_still_requires_grade_allocation_and_alignment(self):
        slots = {2, 3}
        observed = dict.fromkeys((*audit.DRAW_SIDE, "source_heat_meter"), slots)
        self.assertEqual(audit.same_clock_coverage(observed, slots)["source_calorimetry_with_grade_hours"], 0)
        observed["source_grade"] = slots
        self.assertEqual(audit.same_clock_coverage(observed, slots)["qualified_pair_hours"], 0)
        observed.update({"existing_uses_and_bypass": {2, 3}, "interlogger_alignment": {2}})
        self.assertEqual(audit.same_clock_coverage(observed, slots)["qualified_pair_hours"], 1)

    def test_receipt_distinguishes_unobserved_from_zero(self):
        result = audit.audit()
        self.assertEqual(result, json.loads((audit.HERE / "receipt.json").read_bytes()))
        self.assertEqual(result["thermal_coverage"]["qualified_pair_hours"], 0)
        self.assertEqual(result["verdict"], "DATA_NOT_READY")
        for name in ("matched_event_count", "leading_duration_hours", "surplus_heat_kwh"):
            self.assertIsNone(result[name])


if __name__ == "__main__":
    unittest.main(verbosity=2)
