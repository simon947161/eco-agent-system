"""Check observation/infill separation, nominal dates and archive precedence."""
from datetime import date
import unittest

from park_rain import archive_chain, decode


class Rain(unittest.TestCase):
    def test_station_date_zero_infill_and_deaccumulation(self):
        # The three rain fields are respectively native zero, infill and deaccumulated.
        src=(b" 71041_20261102\n"
             b" 7104120261128 16.5 0 11.5 0   0.0 0  4.8\n"
             b" 7104120261129 14.7 0  8.9 0  48.625  3.0\n"
             b" 7104120261130 16.0 0  5.0 0   4.915  1.8\n")
        data=decode(src,"71041",date(2026,11,2),date(2026,11,28),date(2026,11,30))
        self.assertEqual([r["value"] for r in data.values()],[0.0,None,None])
        self.assertEqual([r["sourceCode"] for r in data.values()],[0,25,15])
        self.assertRaises(ValueError,decode,src,"71032",date(2026,11,2),date(2026,11,28),date(2026,11,30))

    def test_cumulative_delta_needs_current_month_anchor(self):
        a,b=date(2026,12,2),date(2026,12,5)
        files={b:dict(stamp=b,anchor=a),a:dict(stamp=a,anchor=date(2025,2,2))}
        self.assertEqual(archive_chain(files,date(2026,11,27)),[files[a],files[b]])
        self.assertEqual(archive_chain(files,date(2026,12,4)),[files[b]])
        self.assertRaises(ValueError,archive_chain,{b:files[b]},date(2026,11,27))
