import unittest
from classify import metrics, review, dog


class Clip(unittest.TestCase):
    def test_unknown(self):
        for p in [True, False]:
            r = dog.report(review("x", p, []))
            self.assertEqual(r["abstained"], 1)
            self.assertEqual(r["days"][0]["events"], 0)

    def test_correction(self):
        r = dog.report(review("x", True, [{"id":"x","label":"other","context":"rain"}]))
        self.assertEqual(r["corrections"][0]["before"]["label"], "candidate")
        self.assertEqual(r["abstained"], 0)

    def test_metrics(self):
        self.assertAlmostEqual(metrics([(1,0),(0,0)])["macro_F1"], 1/3)
        self.assertIsNone(metrics([(1,0),(0,0)])["precision"])
        self.assertEqual(metrics([(1,1),(0,0)])["macro_F1"], 1)
