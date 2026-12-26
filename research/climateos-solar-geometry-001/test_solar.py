import unittest
from datetime import UTC, date, datetime, timedelta
from math import asin, degrees

import solar as g
import verify

T = datetime(2027, 1, 1, 4, tzinfo=UTC)
SYD = "Australia/Sydney"


class Geometry(unittest.TestCase):
    def test_frame(self):
        for i in range(0, 366, 9):
            t = T + timedelta(days=i, hours=i % 24)
            s = g.sun(t)
            p, l = s["subsolar_deg"]
            self.assertAlmostEqual(g.point(s, p, l)["mu"], 1, delta=1e-8)
            self.assertAlmostEqual(
                g.point(s, -p, g.wrap(l + 180))["mu"], -1, delta=1e-8
            )
            self.assertIsNone(g.point(s, p, l)["azimuth_deg"])
            for lat in (-90, -66.56, 0, 33, 90):
                for lon in (-180, -30, 0, 90, 180):
                    q = g.point(s, lat, lon)
                    mu = g.dot(s["sun_ecef"], g.normal(lat, lon))
                    self.assertAlmostEqual(q["mu"], mu, delta=1e-8)
                    self.assertEqual(q["phase"] == "day", mu > 1e-14)
                    self.assertAlmostEqual(
                        q["altitude_deg"], degrees(asin(mu)), delta=1e-8
                    )
                    self.assertGreaterEqual(q["toa_w_m2"], 0)
                    if mu < 0:
                        self.assertEqual(q["toa_w_m2"], 0)
                    if abs(lat) == 90:
                        self.assertIsNone(q["azimuth_deg"])
                    else:
                        self.assertTrue(0 <= q["azimuth_deg"] < 360)
            self.assertEqual(g.point(s, 0, -180), g.point(s, 0, 180))
            after = g.sun(t + timedelta(seconds=1))
            for e in g.terminator(s):
                v = e["ecef"]
                self.assertAlmostEqual(g.dot(v, v), 1, delta=1e-8)
                self.assertAlmostEqual(g.dot(v, s["sun_ecef"]), 0, delta=1e-8)
                if e["edge"] != "tangent":
                    self.assertEqual(
                        g.dot(v, after["sun_ecef"]) > 0, e["edge"] == "dawn"
                    )

    def test_twilight_and_bearing(self):
        s = dict(g.sun(T), sun_ecef=(1, 0, 0), subsolar_deg=[0, 0])
        for l, expected in [
            (89, "day"),
            (90, "boundary"),
            (90.5, "civil"),
            (99, "nautical"),
            (105, "astronomical"),
            (110, "night"),
        ]:
            self.assertEqual(g.point(s, 0, l)["phase"], expected)
        for p, l, az in [
            (-1, 0, 0),
            (0, -1, 90),
            (1, 0, 180),
            (0, 1, 270),
            (0, 180, None),
        ]:
            self.assertEqual(g.point(s, p, l)["azimuth_deg"], az)

    def test_clock(self):
        self.assertEqual(
            g.sun(T), g.sun(g.local_utc(datetime(2027, 1, 1, 12), "Asia/Shanghai"))
        )
        for month, day, hours in [(4, 4, 25), (10, 3, 23)]:
            a = g.daily(date(2027, month, day), SYD, -36, 149)
            self.assertEqual(a["seconds"], hours * 3600)
            self.assertEqual(a["events"][0]["utc_day_shift"], -1)
            with self.assertRaises(ValueError):
                g.local_utc(datetime(2027, month, day, 2, 30), SYD)
        wall = datetime(2027, 4, 4, 2, 30)
        self.assertEqual(
            g.local_utc(wall, SYD, 1) - g.local_utc(wall, SYD, 0), timedelta(hours=1)
        )
        island = g.daily(date(2027, 1, 1), "Pacific/Kiritimati", 1.87, -157.4)
        self.assertEqual(island["events"][0]["utc_day_shift"], -1)

    def test_bad_inputs(self):
        for p, l in [(91, 0), (0, 181), (float("nan"), 0)]:
            self.assertRaises(ValueError, g.normal, p, l)
        self.assertRaises(ValueError, g.sun, T.replace(tzinfo=None))
        self.assertRaises(ValueError, g.sun, T.replace(year=2101))
        self.assertRaises(ValueError, g.daily, date(2011, 12, 30), "Pacific/Apia", 0, 0)

    def test_high_latitude(self):
        for lat in (66.56, 80, 90, -80, -90):
            a = g.daily(date(2027, 6, 21), "UTC", lat, 0)
            self.assertEqual(a["events"], [])
            self.assertEqual(a["status"], "polar_day" if lat > 0 else "polar_night")
            self.assertEqual(a["daylight_s"], 86400 if lat > 0 else 0)
        for day, kinds in [(17, ["rise"]), (18, ["set", "rise"])]:
            a = g.daily(date(2027, 5, day), "Europe/Oslo", 69.65, 18.96)
            self.assertEqual(a["status"], "cross_boundary")
            self.assertEqual([e["kind"] for e in a["events"]], kinds)
            for e in a["events"]:
                q = g.point(g.sun(datetime.fromisoformat(e["utc"])), 69.65, 18.96)
                self.assertAlmostEqual(q["altitude_deg"], -0.833, delta=1e-5)

    def test_reference(self):
        verify.run()
