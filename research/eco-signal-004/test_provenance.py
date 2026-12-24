import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

old = Path(__file__).resolve().parent.parent / "eco-signal-003"
sys.path.insert(0,str(old))
import boundaries


class Provenance(unittest.TestCase):
    def setUp(self):
        d = json.loads((old/"example.json").read_text())
        self.w,self.a = d["window"], d["annotations"]

    def test_forgeries(self):
        for edit in [dict(evidence="arbitrary"),dict(onset="2026-01-01T23:59:59.800Z"),
                     dict(offset="2026-01-02T00:00:00.400Z"),dict(id="different"),
                     dict(reviewer="admin"),dict(annotation_version="next"),dict(label="candidate")]:
            self.assertRaises(ValueError,boundaries.verified,self.w,[dict(self.a[0],**edit)])

    def test_window_or_relabel(self):
        for edit in [dict(until="2026-01-02T00:00:04Z"),dict(effort_s=0),dict(verified=True)]:
            self.assertRaises(ValueError,boundaries.verified,dict(self.w,**edit),self.a)
        self.assertRaises(ValueError,boundaries.verified,dict(self.w,record="real"),
                          [dict(self.a[0],record="real")])

    def test_trust_root(self):
        with patch.object(Path,"read_text",return_value='{"approval":"yes"}'):
            self.assertRaises(ValueError,boundaries.verified,self.w,self.a)

    def test_midnight_counts(self):
        r=boundaries.verified(self.w,self.a)
        self.assertEqual(r["unique_events"],1)
        self.assertFalse(r["official"])
        self.assertEqual([d["events"] for d in r["days"]],[1,0])
        self.assertEqual([d["interval_fragments"] for d in r["days"]],[1,1])
        self.assertAlmostEqual(sum(d["minutes"]*60 for d in r["days"]),.6)
