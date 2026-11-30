"""Checks on clock integrity, measurement boundaries and chart decisions."""
import copy
import unittest
from decimal import Decimal

import replay


class EnnstalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = replay.read_inputs()
        cls.points = replay.figure_points()

    def test_regular_grid_and_independent_energy_sum(self):
        result = replay.measured_tables(self.tables)["transient_experiment_10286918"]
        self.assertEqual(result["intervals"], 8969)
        self.assertEqual(result["first_last_s"], [0, 44845])
        samples = replay.values(self.tables[replay.TRANSIENT], "Q_dot_SI_exp", "kW")
        weighted_sum = sum(samples) - (samples[0] + samples[-1]) / 2
        energy_at_receipt_precision = (weighted_sum * 5 / 3600).quantize(Decimal("0.001"))
        self.assertEqual(energy_at_receipt_precision, Decimal("1823.775"))
        self.assertEqual(result["hp_output_kwh_trapezoids"], float(energy_at_receipt_precision))

    def test_simulated_columns_do_not_enter_experimental_integral(self):
        tables = copy.deepcopy(self.tables)
        header, _, rows = tables[replay.TRANSIENT]
        for i, field in enumerate(header):
            if field.endswith("_sim"):
                for row in rows:
                    row[i] = "unused"
        self.assertEqual(replay.measured_tables(tables), replay.measured_tables(self.tables))

    def test_clock_gap_and_duplicate_are_rejected(self):
        for time in ("0", "10"):
            with self.subTest(time=time):
                tables = copy.deepcopy(self.tables)
                header, _, rows = tables[replay.TRANSIENT]
                rows[1][header.index("Time")] = time
                with self.assertRaisesRegex(ValueError, "not continuous"):
                    replay.measured_tables(tables)

    def test_unit_change_and_nonfinite_measurement_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "unit changed"):
            replay.values(self.tables[replay.TRANSIENT], "Q_dot_SI_exp", "W")
        with self.assertRaisesRegex(ValueError, "non-finite"):
            replay.values((["power"], ["kW"], [["NaN"]]), "power", "kW")

    def test_separate_clocks_and_simulation_only_tables(self):
        result = replay.measured_tables(self.tables)
        self.assertEqual(result["separate_mixed_transient_7405056"]["repeated_time_rows"], 2127)
        self.assertEqual(result["counts_by_file"][replay.STEADY], 8)
        self.assertEqual(len(result["simulation_only_files"]), 4)
        conditions = result["standalone_operating_points_14802917"]
        self.assertEqual(conditions["operating_points"], 30)
        self.assertIsNone(conditions["common_time_axis"])

    def test_local_rise_order_persists_over_readable_range(self):
        for threshold in (45, 50, 75):
            rises = replay.chart_results(self.points, threshold)["bracketed_rises"]
            self.assertEqual(rises["noon"]["order"], "CIP1_HEAT_RECEIPT_FIRST")
            self.assertEqual(rises["afternoon"]["order"], "HP_OUTPUT_FIRST")
        with self.assertRaisesRegex(ValueError, "do not bracket"):
            replay.chart_results(self.points, 90)

    def test_touching_or_overlapping_onsets_have_no_direction(self):
        self.assertEqual(replay.compare([1, 2], [2, 3]), "ONSET_UNRESOLVED")
        self.assertEqual(replay.compare([1, 2.5], [2, 3]), "ONSET_UNRESOLVED")

    def test_overlap_needs_coincident_positive_meters(self):
        for field, value in (("h", 18), ("lower", 50)):
            points = copy.deepcopy(self.points)
            points["overlap_hp"][field] = value
            with self.assertRaisesRegex(ValueError, "do not coincide"):
                replay.chart_results(points)
        self.assertAlmostEqual(replay.chart_results(self.points)["overlap_at_chart_resolution_h"], 17.20, 2)

    def test_net_inventory_and_missing_net_draw_are_distinct(self):
        receipt = replay.calculate()
        self.assertAlmostEqual(receipt["same_day_2026_paper"]["acid_net_inventory_change_m3"], -5, 1)
        self.assertEqual(receipt["available_source_vs_net_cleaning_draw"], "DATA_NOT_READY")
        for key in ("raw_source_to_net_draw_lag_hours", "raw_source_to_net_draw_paired_events",
                    "net_water_draw_m3", "allocable_source_heat_kwh"):
            self.assertIsNone(receipt[key])

    def test_daily_meter_reconciliation(self):
        day = replay.calculate()["published_day_kwh"]
        self.assertEqual(day["total_delivered"], 3116)
        self.assertEqual(day["hp_output"] - day["total_delivered"], 52)


if __name__ == "__main__":
    unittest.main()
