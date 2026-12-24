"""Synthetic only. No external input."""
import unittest
from compound import detect, summary


class Synthetic(unittest.TestCase):
    def setUp(self):
        self.ref = {(1979+i, 1): (i, i) for i in range(36)}
        self.m = {**self.ref, (2015, 1): (32, 3), (2016, 1): (31.5, 1),
                  (2017, 1): (40, 3.5), (2015, 2): (40, 0)}

    def test_strict_and_month(self):
        f = detect(self.ref, self.m, "raw")
        self.assertEqual(len(f), 120)
        self.assertIsNone(f[2015, 2])
        self.assertTrue(f[2015, 1])
        self.assertEqual(summary(f), (1, 3, 1/3))

    def test_zero(self):
        z = dict.fromkeys(self.ref, (0, 0))
        self.assertFalse(detect(z, {(2015, 1): (50, 0)}, "raw")[2015, 1])

    def test_missing(self):
        self.m[2015, 1] = (float("nan"), 1)
        self.assertEqual(summary(detect(self.ref, self.m, "raw")), (0, 2, 0))
        del self.ref[1979, 1]
        self.assertEqual(summary(detect(self.ref, self.m, "raw")), (0, 0, None))

    def test_shift_and_repeat(self):
        self.m.update({k: (t+10, p) for k, (t, p) in self.ref.items()})
        f = detect(self.ref, self.m, "own")
        self.assertFalse(f[2015, 1])
        self.assertTrue(detect(self.ref, self.m, "raw")[2015, 1])
        self.assertEqual(f, detect({}, self.m, "own"))

    def test_independent_cartesian(self):
        ref = {(y, m): (8, 1) for y in range(1979, 2015) for m in range(1, 11)}
        data = {(2015+i, j+1): (i, j) for i in range(10) for j in range(10)}
        self.assertEqual(summary(detect(ref, data, "raw")), (1, 100, .01))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            detect(self.ref, {(2015, 1): (20, -1)}, "raw")
        with self.assertRaises(ValueError):
            detect({}, {}, "forecast")
