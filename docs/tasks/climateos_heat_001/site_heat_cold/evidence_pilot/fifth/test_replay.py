import unittest

from replay import exchanger, load_rows, results


class TimingEvidence(unittest.TestCase):
    def test_flow_table_order_cannot_create_lead_time(self):
        rows = load_rows()
        self.assertEqual(exchanger(rows), exchanger(reversed(rows)))
        self.assertEqual(exchanger(rows)["rows_with_published_timestamps"], 0)

    def test_idle_water_side_is_not_paired_heat_recovery(self):
        row = dict(load_rows()[0], cold_us_gpm="0")
        self.assertEqual(exchanger([row])["points_positive_on_both_sides"], 0)

    def test_ambiguous_or_invalid_readings(self):
        row = load_rows()[0]
        with self.assertRaises(ValueError):
            exchanger([row, row])
        for val in ("nan", "-1"):
            with self.subTest(flow=val), self.assertRaises(ValueError):
                exchanger([dict(row, hot_us_gpm=val)])

    def test_both_reference_bases_and_monthly_totals(self):
        r = results()["roros"]
        self.assertEqual(r["fig_6_8_common_days"], 13)
        self.assertEqual(r["fixed_minus_measured_pct_of_measured_T"], -12.6)
        self.assertEqual(r["measured_minus_fixed_pct_of_fixed_T"], 14.4)
        self.assertEqual(r["monthly_volume_comparison"]["jan_feb"]["chart_units_2025"], 293)
        self.assertEqual(r["monthly_volume_comparison"]["jan_mar"]["change_percent_of_2024"], -51.05)

    def test_missing_orders_are_not_zero(self):
        for site in results()["public_event_coverage"].values():
            self.assertEqual(site["status"], "DATA_NOT_READY")
            for key in ("source_first_episodes", "overlap_minutes", "draw_first_episodes",
                        "qualified_kWh", "lag_minutes"):
                self.assertIsNone(site[key])


if __name__ == "__main__":
    unittest.main()
