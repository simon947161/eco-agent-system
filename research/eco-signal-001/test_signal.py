import json
from pathlib import Path
import unittest

from dog import report
from eco import evaluate, fixture, SITES


class Review(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(Path("events.json").read_text())
        self.rows = self.doc["events"]

    def day(self, gap=5):
        return report(self.doc, gap)["days"][0]

    def test_gap_and_order(self):
        self.assertEqual(self.day()["bout_count"], 1)
        self.assertEqual(self.day(4)["bout_count"], 2)
        self.assertEqual(self.day()["minutes"], .25)
        self.assertEqual(self.day()["events_per_hour"], 120)
        self.assertEqual(len(self.day()["no_accepted_bark"]), 3)

    def test_nested_overlap(self):
        self.rows[0]["start"] = "2026-01-01T12:00:10Z"
        self.assertAlmostEqual(self.day()["minutes"], 20/60)
        self.rows[0]["end"] = "2026-01-01T12:00:11Z"
        self.assertAlmostEqual(self.day()["minutes"], 10/60)

    def test_review(self):
        r = report(self.doc)
        self.assertEqual(r["abstained"], 1)
        self.assertEqual(r["corrections"][1]["before"]["label"], "candidate")
        self.assertEqual(r["events"][1]["context"], "door moved")
        self.doc["reviews"] = []
        self.assertEqual(self.day()["events"], 1)

    def test_duplicate(self):
        self.rows.append(self.rows[1].copy())
        self.assertEqual(self.day()["events"], 2)
        self.rows[-1]["label"] = "other"
        self.assertRaises(ValueError, self.day)

    def test_empty_and_missing(self):
        del self.rows[0]["start"]
        self.assertRaises(KeyError, self.day)
        self.doc.update(events=[], reviews=[])
        self.assertEqual(self.day()["bout_count"], 0)
        self.assertEqual(len(self.day()["no_accepted_bark"]), 1)

    def test_invalid(self):
        for start in ("2026-01-01T12:00:26Z", "2026-01-01T12:00:20"):
            self.rows[0]["start"] = start
            self.assertRaises(ValueError, self.day)
        self.assertRaises(ValueError, self.day, -1)

    def test_rollover(self):
        row = dict(id="z", label="bark", start="2026-01-01T23:59Z", end="2026-01-02T00:01Z")
        self.doc.update(events=[row], reviews=[], until=row["end"])
        self.assertEqual([d["minutes"] for d in report(self.doc)["days"]], [1, 1])

    def test_holdout_and_missing(self):
        w, b, y = fixture()
        r = evaluate(w, b, y)
        self.assertEqual((r["train"], r["test"]), (21, 8))
        self.assertEqual((r["weather"], r["bio"], r["wrong_site"]), (.25, .125, .272569))
        del b[SITES[-1], 8]
        self.assertEqual(evaluate(w, b, y)["test"], 7)

    def test_future(self):
        for i in (0, 1):
            data = fixture()
            data[i][SITES[-1], 8] = (0, 9)
            self.assertRaises(ValueError, evaluate, *data)
