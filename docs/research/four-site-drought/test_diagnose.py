from datetime import date, timedelta
import unittest

from diagnose import (SITES, drying_direction, low_precip_comparison, rank, shared_cutoff,
                      window)


class DroughtDiagnosticTests(unittest.TestCase):
    def test_missing_day_is_not_zero_rain(self):
        end = date(2026, 11, 25)
        self.assertIsNone(window({end: {'rain': 0}}, 'rain', end, 2, sum))
        self.assertEqual(window({end: {'rain': 0}}, 'rain', end, 1, sum), 0)

    def test_ties_and_direction(self):
        self.assertEqual(rank(0, [0] * 150), 50)
        self.assertIsNone(rank(0, [0] * 149))
        self.assertEqual(drying_direction(30, 15), '继续变干')
        self.assertEqual(drying_direction(8, 15), '低位回升')

    def test_cutoff_uses_same_complete_day_for_four_sites(self):
        as_of = date(2026, 12, 2)
        data = {site: {as_of - timedelta(days=i): {'rain': 0, 'et0': 2, 'soil': 0.25}
                       for i in range(1, 75)} for site in SITES}
        data['Tumut'][as_of - timedelta(days=1)]['rain'] = None
        self.assertEqual(shared_cutoff(data, as_of), as_of - timedelta(days=2))
        data['Tumut'].clear()
        with self.assertRaises(ValueError):
            shared_cutoff(data, as_of)

    def test_little_rain_light_wind_can_coincide_with_drying(self):
        end = date(2026, 11, 25)
        rows = {end - timedelta(days=i): {'rain': 0.2, 'wind': 5, 'soil': 0.25 + i * 0.001}
                for i in range(13)}
        result = low_precip_comparison(rows, end)
        self.assertEqual(result['light']['n'], 4)
        self.assertAlmostEqual(result['light']['median_soil_change_mm'], -3)
        self.assertIsNone(result['other']['median_soil_change_mm'])


if __name__ == '__main__':
    unittest.main()
