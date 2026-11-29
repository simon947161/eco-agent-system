"""Regression and rejection examples for the timing protocol; no network dependencies."""
import hashlib
import json
import unittest
from datetime import date, datetime
from fractions import Fraction
from unittest.mock import patch
from xml.etree import ElementTree

import replay_timing as r


class TimingChecks(unittest.TestCase):
    def test_cutoff_ties_are_order_independent(self):
        group = [(0, 0), (1, 6), (1, 12), (1, 18), (2, 20), (3, 30)]
        for rows in (group, group[::-1]):
            self.assertEqual(r.tail_mean(rows, 2, high=False), 6)
            self.assertEqual(r.tail_mean(rows, 2, high=True), 25)
            self.assertEqual(r.contrast(rows, 2)["delta_kw"], 19)

    def test_equal_meter_levels_have_identical_tail_means(self):
        self.assertEqual(r.contrast([(5, v) for v in (0, 1, 9, 20)], 1)["delta_kw"], 0)

    def test_double_adjustment_and_deletion_recover_known_slope(self):
        grid = {}
        for d in range(4):
            grid[d] = {}
            for h in range(24):
                x = Fraction(2*d + 3*h + (d+1)*(h % 5))
                y = 40*d - 5*h - x/2
                grid[d][h] = (x, y)
        self.assertEqual(r.adjusted_slope(grid), -50)
        self.assertEqual(r.crossed_slope(grid), (-50, 6*276))
        for d in grid:
            self.assertEqual(r.adjusted_slope({k: row for k, row in grid.items() if k != d}), -50)

    def test_additive_levels_without_residual_variation(self):
        grid = {d: {h: (Fraction(d+h), Fraction(d-h)) for h in range(24)} for d in (1, 2, 3)}
        self.assertIsNone(r.adjusted_slope(grid))
        self.assertEqual(r.crossed_slope(grid), (None, 3*276))

    def test_direction_flags_nonnegative_and_unestimable_results(self):
        result = r.direction(-1, 0, -1, {"positive": 2})
        self.assertEqual(result["status"], "DIRECTION_NOT_PRESERVED")
        self.assertEqual(result["nonnegative"], ["within_clock", "omit_positive"])
        self.assertEqual(r.direction(-1, -1, None, {})["undefined"], ["adjusted"])

    def test_missing_hour_and_duplicate_refused(self):
        sample = r.hourly.parse(r.hourly.INPUT.read_bytes())
        for rows in (sample[:-1], sample + [sample[0]]):
            with self.subTest(count=len(rows)), self.assertRaises(ValueError):
                r.balanced_grid(rows)

    def test_changed_hourly_bytes_refused(self):
        with self.assertRaises(ValueError):
            r.hourly_results(r.hourly.INPUT.read_bytes().replace(b"\r\n", b"\n"))

    def test_changed_daily_bytes_refused(self):
        with self.assertRaisesRegex(ValueError, "MD5"):
            r.annual_context(r.DAILY.read_bytes() + b"\n", [])

    def test_incomplete_or_mislabeled_daily_source_refused(self):
        raw = r.DAILY.read_bytes()
        examples = [(b"\r\n".join(raw.splitlines()[:-1]), "calendar"),
                    (raw.replace(b"03.12.2021", b"02.12.2021"), "duplicate"),
                    (raw.replace(b"0,261206504", b"1,261206504"), "outside")]
        for changed, message in examples:
            with self.subTest(reason=message), patch.object(r, "DAILY_MD5", hashlib.md5(changed).hexdigest()):
                with self.assertRaisesRegex(ValueError, message):
                    r.annual_context(changed, [])

    def test_archive_matches_original_and_receipt(self):
        receipt = r.make_receipt()
        normalized = json.loads(json.dumps(receipt, default=r.rounded))
        self.assertEqual(normalized, json.loads((r.HERE / "timing_receipt.json").read_bytes()))
        audit = json.loads((r.FISH / "receipt.json").read_bytes())
        pooled = receipt["hourly"]["pooled_60_per_tail"]
        for arm, group in (("low_kw", "lowest"), ("high_kw", "highest")):
            self.assertAlmostEqual(float(pooled[arm]), audit[group + "_quarter_by_refrigeration_kw"]["mean_boiler_kw"], places=6)
        annual = receipt["annual_context"]
        self.assertEqual(annual["status"], "VERIFIED")
        self.assertEqual(annual["lower"] + annual["equal"] + annual["higher"], 356)

    def test_independent_window_rank_and_sample_means(self):
        # Independent direct slice over the publisher's calendar order.
        lines = r.DAILY.read_text(encoding="utf-8").splitlines()[1:]
        dates, daily = zip(*[(datetime.strptime(row.split("\t")[0], "%d.%m.%Y").date(),
                              Fraction(row.split("\t")[-1].replace(",", "."))) for row in lines])
        self.assertEqual(dates[4:14], tuple(date(2021, 1, i) for i in range(5, 15)))
        sample = sum(daily[4:14])
        rolling = [sum(daily[i:i+10]) for i in range(356)]
        # Identical input profiles must have zero normalized discrepancy.
        annual = r.annual_context(r.DAILY.read_bytes(), dict(zip(dates[4:14], daily[4:14])))
        self.assertEqual(annual["supplemental_profile_check"]["max_absolute_difference_ppm_of_window_peak"], 0)
        self.assertEqual(annual["sample_mean"], sample / 10)
        self.assertEqual(annual["remaining_mean"], (sum(daily) - sample) / 355)
        self.assertEqual(annual["lower"], sorted(rolling).index(sample))

    def test_missing_daily_file_preserves_hourly_evidence(self):
        with patch.object(r, "DAILY", r.HERE / "no-such-daily-table.txt"):
            report = r.make_receipt()
        self.assertEqual(report["annual_context"]["status"], "NOT_VERIFIED")
        self.assertEqual(report["hourly"]["decision"]["status"], "WINDOW_DIRECTION_PRESERVED")

    def test_chart_plots_every_daily_mean_on_its_labelled_axis(self):
        chart = ElementTree.parse(r.HERE / "daily_contrast.svg")
        ns = {"s": "http://www.w3.org/2000/svg"}
        rows = chart.findall(".//s:g[@data-low-kw]", ns)
        receipt = json.loads((r.HERE / "timing_receipt.json").read_bytes())
        groups = receipt["hourly"]["within_date"]["groups"]
        self.assertEqual({row.attrib["id"][1:] for row in rows}, set(groups))
        for row in rows:
            values = groups[row.attrib["id"][1:]]
            low, high = row.findall("s:circle", ns)
            for point, key in ((low, "low_kw"), (high, "high_kw")):
                self.assertAlmostEqual(float(point.attrib["cx"]), 145 + 1.95*values[key], delta=0.0051)
            self.assertEqual(row.findall("s:text", ns)[-1].text.replace("−", "-"),
                             f"{values['delta_kw']:.2f}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
