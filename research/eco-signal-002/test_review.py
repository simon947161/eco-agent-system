import ast
import json
from pathlib import Path
import subprocess
import sys
import unittest

OLD = Path(__file__).resolve().parent.parent / "eco-signal-001"
sys.path.insert(0, str(OLD))
import dog
import eco


class Review(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads((OLD/"events.json").read_text())

    def test_replay(self):
        def run(*args):
            return subprocess.check_output([sys.executable, "-B", *args], cwd=OLD, text=True)
        self.assertEqual(json.loads(run("dog.py", "events.json", "5")),
                         json.loads((OLD/"example.json").read_text()))
        self.assertEqual(ast.literal_eval(run("eco.py")), ast.literal_eval((OLD/"eco.txt").read_text()))

    def test_gap(self):
        day = dog.report(self.doc, 4)["days"][0]
        self.assertEqual((day["bout_count"], day["minutes"]*60), (2, 15))

    def test_holdout(self):
        args = eco.fixture()
        before = eco.evaluate(*args)
        for d in range(8):
            args[1][eco.SITES[-1], d] = (99, d)
        self.assertEqual(before, eco.evaluate(*args))

    def test_local_midnight(self):
        a, b = "2026-01-01T23:59+11:00", "2026-01-02T00:01+11:00"
        doc = {"from": a, "until": b, "events": [dict(id="x", start=a, end=b, label="bark")],
               "source": "SYNTHETIC"}
        self.assertEqual(len(dog.report(doc)["days"]), 1)

    def test_abstention(self):
        self.doc.update(events=self.doc["events"][-1:], reviews=[])
        r = dog.report(self.doc)
        self.assertEqual((r["abstained"], r["days"][0]["minutes"]), (1, 0))

    def test_duplicate_interval_distinct_ids(self):
        self.doc["events"].append(dict(self.doc["events"][0], id="extra"))
        day = dog.report(self.doc)["days"][0]
        self.assertEqual((day["events"], day["minutes"]), (3, .25))
