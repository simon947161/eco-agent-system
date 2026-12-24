import json
from pathlib import Path
import unittest
from boundaries import dog
from classify import metrics


class Archive(unittest.TestCase):
    def test_split_and_scores(self):
        report = json.loads(Path("results.json").read_text())
        rows = report["rows"]
        for field in ("credit","src","sha256"):
            self.assertEqual(len({r[field] for r in rows}),47)
        self.assertEqual(report["threshold"],0)
        for method in ("negative","rms","centroid"):
            pairs = []
            for row in rows:
                fold = int(row["file"][0])
                self.assertEqual(row["split"],{4:"cal",5:"test"}.get(fold,"train"))
                if fold == 5:
                    pred = report["predictions"][row["src"]]
                    pairs.append((int(row["category"]=="dog"),pred[method]))
                    self.assertEqual(pred["rms"],int(row["features"][0]>=2.5))
                    self.assertEqual(pred["centroid"],int(pred["score"]>=0))
            self.assertEqual(metrics(pairs),report["results"][method])

    def test_counts(self):
        r = json.loads(Path("timing.json").read_text())
        self.assertEqual(len(r["files"]),10)
        self.assertEqual(sum(f["reference"] for f in r["files"]),r["tp"]+r["fn"])
        self.assertEqual(sum(f["proposed"] for f in r["files"]),r["tp"]+r["fp"])
        self.assertAlmostEqual(r["false_per_valid_hour"],r["fp"]*3600/r["seconds"])
        self.assertAlmostEqual(r["bias_s"],r["proposed_seconds"]-r["reference_seconds"])
