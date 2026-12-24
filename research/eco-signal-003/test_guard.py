import json
import unittest
from pathlib import Path
from boundaries import verified, dog
from classify import review, metrics


class Guard(unittest.TestCase):
    def setUp(self):
        doc = json.loads(Path("example.json").read_text())
        self.w, self.a = doc["window"], doc["annotations"]

    def test_promotion(self):
        edits = [{"id":"clip","label":"bark"}]
        for flag in [True, False]:
            self.assertRaises(ValueError, review, "clip", flag, edits)
            doc = review("clip", flag, [])
            self.assertIsNone(dog.report(doc)["days"][0]["minutes"])
            doc["reviews"] = edits
            self.assertRaises(ValueError, dog.report, doc)
            del doc["scope"]
            self.assertRaises(ValueError, dog.report, doc)
            doc["source"] = "other recorder"
            self.assertRaises(ValueError, dog.report, doc)

    def test_midnight(self):
        r = verified(self.w, self.a)
        self.assertEqual([d["minutes"]*60 for d in r["days"]], [.3,.3])
        self.assertEqual(r["ledger"], self.a)

    def test_bad_evidence(self):
        for change in [dict(verified=False), dict(verified=1), dict(evidence=" "),
                       dict(record="other"),dict(onset=self.w["from"], offset=self.w["until"]),
                       dict(offset="2026-01-02T00:00:04Z"),dict(onset=self.a[0]["offset"])]:
            self.assertRaises(ValueError,verified,self.w,[dict(self.a[0],**change)])

    def test_conflicts(self):
        for change in [dict(id="other"),dict(id="other",onset="2026-01-02T00:00:00Z"),
                       dict(onset="2026-01-02T00:00:01Z",offset="2026-01-02T00:00:02Z")]:
            self.assertRaises(ValueError,verified,self.w,self.a+[dict(self.a[0],**change)])

    def test_absence(self):
        for status in ("unknown","missing"):
            self.assertIsNone(verified(dict(self.w,status=status),[])["days"])

    def test_denominators(self):
        for pairs in [[],[(0,0)],[(1,1)],[(1,0)],[(0,1)]]:
            self.assertIsNone(metrics(pairs)["macro_F1"])
        self.assertIsNone(metrics([(0,1)])["recall"])
