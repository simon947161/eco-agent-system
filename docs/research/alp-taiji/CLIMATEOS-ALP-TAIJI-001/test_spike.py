import unittest
from datetime import datetime, timezone
from spike import average, rain, weather

a, b, c = [datetime(2020, 1, d, tzinfo=timezone.utc) for d in (1, 2, 3)]
rows = [(7, "degC", a, b), (3, "degC", a, b)]


class Synthetic(unittest.TestCase):
    def test_area(self):
        self.assertEqual(average(rain(8, "mm/day"), [.25]*4), 8)
        self.assertEqual(average([4, 8], [.25, .75]), 7)

    def test_order_repeat(self):
        for _ in range(2):
            self.assertEqual(weather(rows, [.75, .25]), (6, (3, 7, 7)))

    def test_missing_weights(self):
        for weights in ([], [.1, .2], [-1, 2], [None, 1]):
            with self.assertRaises(ValueError):
                weather(rows, weights)
        with self.assertRaises(ValueError):
            average([None], [1])

    def test_metadata(self):
        for r in ((3, "K", a, b), (3, "degC", a, c), (3, "degC", b, a)):
            with self.assertRaises(ValueError):
                weather([rows[0], r], [.5, .5])
        with self.assertRaises(ValueError):
            weather([(3, "degC", b, a)], [1])
        with self.assertRaises(ValueError):
            rain(8, "kg")
