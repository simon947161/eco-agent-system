"""Regression checks for source isolation, native missing records and stale retention."""
import unittest
from datetime import datetime, timezone
from park_observations import build, station_check, timestamp

NOW=datetime(2026,12,2,23,tzinfo=timezone.utc)

def station(records=None):
    return dict(id="A",name="Test",provider="fixture",url="https://example.com/station",lat=-36,lon=148,
                series=[dict(metric="rain",unit="mm",sourceUrl="https://example.com/rain",
                             records=records if records is not None else [dict(time="2026-12-02",value=0.0,quality="0")])])

class StationRecords(unittest.TestCase):
    def test_offset_required(self):
        with self.assertRaises(ValueError):
            timestamp("2026-12-01T09:00:00")

    def test_duplicate_instants_rejected(self):
        rows=[dict(time=k,value=0,quality="0") for k in ["2026-12-01T00:00:00Z","2026-12-01T11:00:00+11:00"]]
        with self.assertRaises(ValueError):
            station_check(station(rows),NOW)

    def test_missing_not_zero(self):
        rows=[dict(time="2026-12-01",value=None,quality="missing"),dict(time="2026-12-02",value=0,quality="0")]
        data=build(NOW,None,{"rain":lambda _:dict(stations=[station(rows)])})
        self.assertEqual(data["counts"],{"rain":1})
        self.assertIsNone(data["stations"][0]["series"][0]["records"][0]["value"])

    def test_provider_failure_retains_dated_reading(self):
        data=build(NOW,None,{"rain":lambda _:dict(stations=[station()])})
        def unavailable(_):
            raise OSError("offline")
        nxt=build(NOW,data,{"rain":unavailable})
        self.assertEqual(nxt["providers"]["rain"]["status"],"source_unavailable")
        self.assertTrue(nxt["stations"][0]["retained"])
        self.assertEqual(nxt["stations"][0]["series"][0]["records"][0]["time"],"2026-12-02")
