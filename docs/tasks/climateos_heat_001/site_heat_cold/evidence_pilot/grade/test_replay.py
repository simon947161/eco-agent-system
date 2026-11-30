import json
import unittest

from replay import REQUIRED, ROOT, noem, screen, vhile


class EvidenceTest(unittest.TestCase):
    def test_incomplete_windows_cannot_be_pooled(self):
        good = dict.fromkeys(REQUIRED, True)
        first = dict(good, site="a", window="early", source_temperature=False)
        later = dict(good, site="a", window="later", cleaning_net_draw=False)
        other = dict(good, site="b", window="later")
        result = screen([first, later, other])
        self.assertEqual(result["a"]["status"], "DATA_NOT_READY")
        self.assertIsNone(result["a"]["lag_minutes"])
        self.assertEqual(result["b"]["status"], "READY_FOR_EVENT_ANALYSIS")
        self.assertIsNone(result["b"]["lag_minutes"])

    def test_each_required_field_blocks_grade(self):
        for field in REQUIRED:
            with self.subTest(field=field):
                row = dict.fromkeys(REQUIRED, True)
                row.update(site="a", window="day")
                row[field] = False
                self.assertEqual(screen([row])["a"]["windows"]["day"], [field])
                self.assertEqual(screen([row])["a"]["status"], "DATA_NOT_READY")

    def test_published_traces_are_not_zero_filled(self):
        points = json.loads((ROOT / "vhile_points.json").read_bytes())
        v = vhile(points)
        self.assertEqual(v["occluded_days"], ["2025-01-23", "2025-01-28"])
        self.assertEqual(v["readable_pairs"], 13)
        self.assertAlmostEqual(v["common_days_change_percent"], 14.4, places=1)
        self.assertTrue(all(low < 35 < high for low, high
                            in v["tank_inlet_T2_visible_day_range_C"].values()))

    def test_fourth_site_uses_plot_days_and_different_lines(self):
        measurement = noem()
        self.assertEqual(measurement["stream_1"]["approx_plot_day"], 26)
        self.assertEqual(measurement["stream_2"]["approx_plot_day"], 3)
        self.assertEqual(measurement["stream_1"]["approx_peak_C"], 53)
        self.assertEqual(measurement["stream_2"]["approx_peak_C"], 41)


if __name__ == "__main__":
    unittest.main()
