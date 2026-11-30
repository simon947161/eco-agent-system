"""Checks of the archive, event accounting and invalid/ambiguous observations."""
import json
import unittest
from datetime import datetime

import replay


class RorosTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = replay.checked_files()
        cls.receipt = json.loads((replay.ROOT/"receipt.json").read_bytes())

    def sequence(self, values, minutes=None):
        start = datetime(2024, 1, 1)
        return [(start + i*replay.MINUTE, s, d, 0)
                for i, (s, d) in zip(minutes if minutes is not None else range(len(values)), values, strict=True)]

    def test_archive_and_physical_fields(self):
        manifest = json.loads((replay.ROOT/"source/manifest.json").read_bytes())
        self.assertEqual(len(manifest), 10)
        self.assertEqual(len(self.files), 8)
        for prefix in ("10497515/05_", "10497515/06_"):
            fields = replay.read_csv(self.files, prefix).fieldnames
            self.assertTrue(set(replay.FLOW) <= set(fields))
            self.assertFalse(any(f.startswith("t_tur") or f.startswith("t_retur") for f in fields))

    def test_two_directions_and_coincidence(self):
        for pattern, expect in (([(0,0),(1,0),(1,1),(0,0)], "surplus_first"),
                                ([(0,0),(0,1),(1,1),(0,0)], "draw_first"),
                                ([(0,0),(1,1),(0,0)], "same_minute")):
            result = replay.scan(self.sequence(pattern), 0)
            self.assertEqual(result["episodes"][expect], 1)
            self.assertEqual(result["samples"]["both_active"], 1)

    def test_overlap_and_same_start_are_distinct(self):
        result = replay.scan(self.sequence([(0,0),(3,0),(0,4),(0,0)]), 1)
        self.assertEqual(result["episodes"]["surplus_first"], 1)
        self.assertEqual(result["samples"]["both_active"], 0)

    def test_censor_both_edges_and_unknown(self):
        rows = self.sequence([(1,0),(1,1),(0,0),(1,0),(None,0),(1,1),(0,0),(1,1)])
        events = []
        result = replay.scan(rows, 0, events=events)
        self.assertEqual(result["episodes"]["censored"], 4)
        self.assertEqual(result["samples"]["invalid"], 1)
        self.assertTrue(all(event["draw_minus_surplus_min"] is None for event in events))

    def test_gaps_block_pairing(self):
        rows = self.sequence([(0,0),(2,0),(1,3),(0,0)], [0,1,8,9])
        result = replay.scan(rows, 0)
        self.assertEqual(result["episodes"]["censored"], 2)

    def test_two_low_samples_separate_events_and_equality_is_low(self):
        result = replay.scan(self.sequence([(1,1),(2,1),(0,0),(0,0),(1,2),(0,0)]), 1)
        self.assertEqual(result["episodes"]["surplus_only"], 1)
        self.assertEqual(result["episodes"]["draw_only"], 1)
        self.assertEqual(result["samples"]["both_low"], 4)

    def test_bad_flow_is_unknown_and_only_affects_relevant_branch(self):
        header = "timestamp;mdot_drain;mdot_CIP;mdot_tank\n"
        files = {"10497515/05_test.csv": (header+"06/03/2023 00:00;5;-1;3\n06/03/2023 00:01;5;;3\n").encode()}
        rows, clock = replay.inputs(files, "10497515/05_", replay.FLOW)
        self.assertEqual(clock["negative_by_column"]["mdot_CIP"], 1)
        self.assertEqual(clock["nonfinite_by_column"]["mdot_CIP"], 1)
        self.assertEqual(replay.scan(rows, 0)["samples"]["invalid"], 2)
        self.assertEqual(replay.scan(rows, 0, "truck_CIP")["samples"]["both_active"], 2)

    def test_duplicate_and_reversed_times_rejected(self):
        header = "timestamp;mdot_drain;mdot_CIP;mdot_tank\n"
        for minute in ("00", "01"):
            table = header+f"06/03/2023 00:01;1;2;3\n06/03/2023 00:{minute};1;2;3\n"
            with self.assertRaisesRegex(ValueError, "out-of-order"):
                replay.inputs({"10497515/05_test.csv":table.encode()}, "10497515/05_", replay.FLOW)

    def test_independent_overlap_count_from_weekly_csv(self):
        for label, prefix, expected in (("2023_winter","10497515/05_",1723),("2023_summer","10497515/06_",4804)):
            count = 0
            for line in replay.read_csv(self.files, prefix):
                src, cip, truck = (float(line[k].replace(",",".")) for k in replay.FLOW)
                count += src > 0 and min(cip,truck) >= 0 and (cip > 0 or truck > 0)
            w = self.receipt["windows"][label]
            self.assertEqual(count, expected)
            self.assertEqual(count, w["primary"]["samples"]["both_active"])
            self.assertEqual(w["meters"]["finite_same_time_cold_glycol_rows"], 10080)

    def test_clock_resolution_checks(self):
        w = self.receipt["windows"]["2023_winter"]["resolution_audit"]
        self.assertEqual((w["linear_channel_blocks"], w["varying_channel_blocks"]), (911,911))
        self.assertEqual(w["anchor_sweeps"][0]["samples"]["both_active"], 71)
        world = self.receipt["windows"]["2024"]
        self.assertEqual(527040-world["clock"]["rows"], 36+1440)
        self.assertEqual(world["primary"]["samples"]["invalid"], 600+8585)

    def test_totals_and_formal_verdict(self):
        for w in self.receipt["windows"].values():
            for run in [w["primary"], *w["branch_comparisons"], *w["sensitivity"]]:
                self.assertEqual(sum(run["samples"].values()), w["clock"]["rows"])
        self.assertEqual(self.receipt["dated_source_temperature_and_net_CIP_timing"], "DATA_NOT_READY")
        self.assertIsNone(self.receipt["qualified_heat_lead_min"])
        self.assertIsNone(self.receipt["qualified_surplus_kwh"])


if __name__ == "__main__":
    unittest.main()
