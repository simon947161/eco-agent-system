import unittest
from datetime import date

from park_snow import archived_rain, source_dates


class SnowCoverageTest(unittest.TestCase):
    def test_seasonal_gaps_and_future_records(self):
        rows = [
            {"-date": "2026-09-10", "snow": [{"-name": "Deep Creek", "#text": "0"}]},
            {"-date": "2026-12-01", "snow": {"-name": "Deep Creek", "#text": ""}},
            {"-date": "2026-12-02", "snow": {"-name": "Deep Creek", "#text": "-9999"}},
            {"-date": "2026-12-04", "snow": {"-name": "Deep Creek", "#text": "7"}},
        ]
        self.assertEqual(source_dates({"2026": {"snowyhydro": {"level": rows}}}, date(2026,12,3)),
                         {"Deep Creek": "2026-09-10"})

    def test_station_archive_zero_has_full_quality_coverage(self):
        site = archived_rain()
        record = site["series"][0]["records"][0]
        self.assertEqual(record["observationDate"], "2026-04-29")
        self.assertEqual(record["value"], 0)
        self.assertTrue(site["archiveOnly"])
        self.assertEqual(site["lat"], -36.375649)


if __name__ == "__main__":
    unittest.main()
