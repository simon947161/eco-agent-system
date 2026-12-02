"""Regression checks for daily date labels, missingness and ERA5 alignment."""
from datetime import date, datetime, timezone
import unittest

from silo_daily import closed_label, comparison, value_fields


class DailyComparisons(unittest.TestCase):
    def test_standard_time_close_and_year_rollover(self):
        self.assertEqual(closed_label(datetime(2026,12,2,22,59,tzinfo=timezone.utc)), date(2026,12,1))
        self.assertEqual(closed_label(datetime(2026,12,2,23,0,tzinfo=timezone.utc)), date(2026,12,2))
        self.assertEqual(closed_label(datetime(2027,1,1,0,tzinfo=timezone.utc)), date(2026,12,31))

    def test_packed_fill_and_true_zero(self):
        meta=dict(_FillValue=-32767, valid_min=-32765, valid_max=32767,scale_factor=.1,add_offset=3276.5)
        self.assertEqual(value_fields(-32765,meta), (0,"interpolated_grid"))
        self.assertEqual(value_fields(-32767,meta), (None,"native_missing"))
        self.assertEqual(value_fields(None,meta), (None,"native_missing"))
        self.assertEqual(value_fields(-32766,meta), (None,"outside_valid_range"))

    def test_semantics_and_no_different_day_substitution(self):
        day=date(2026,11,26)
        era={"Tumut":{day:{"rain":0., "vpd":1.2, "tmax":None}}}
        self.assertEqual(comparison("daily_rain","Tumut",day,era,day),(0.,"era5_reanalysis"))
        self.assertEqual(comparison("daily_rain","Tumut",date(2026,11,27),era,day),(None,"after_era5_cutoff"))
        self.assertEqual(comparison("vp_deficit","Tumut",day,era,day),(12.,"daily_max_different_definition"))
        self.assertEqual(comparison("min_temp","Tumut",day,era,day),(None,"not_comparable"))
        self.assertEqual(comparison("max_temp","Tumut",day,era,day),(None,"era5_missing"))
