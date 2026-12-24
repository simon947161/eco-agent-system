from pathlib import Path
import unittest
import paired as p


class Paired(unittest.TestCase):
    def test_no_reuse(self):
        seen = {l.split()[-1] for l in (p.OLD/"event-manifest.txt").read_text().splitlines()}
        by_source = {}
        sizes = {}
        for name,kind,split,group,*_ in p.selection():
            self.assertNotIn(Path(name).name,seen)
            self.assertEqual(by_source.setdefault(group,split),split)
            if name.endswith(".wav"):
                sizes[split]=sizes.get(split,0)+1
        self.assertEqual(sizes,dict(train=17,cal=14,test=24))

    def test_silence(self):
        x=[0]*44100
        power=p.powers(x,882)
        self.assertEqual(p.locate(x,power,882,44100),[])
        self.assertEqual(p.features(x,882,power,False),[0.]*7)

    def test_abstention_not_deleted(self):
        unknown=dict(ref=1,proposed=1,tp=1,seconds=5,ref_s=.5,gates={"m":None},group="a")
        r=p.summary([unknown],"m")
        self.assertEqual((r["fn"],r["exposure_coverage"],r["abstentions"]),(1,0,1))
        self.assertEqual(r["duration_bias_s"],-.5)
        self.assertIsNone(r["mean_iou"])

    def test_rate_denominator(self):
        row=dict(ref=0,proposed=2,tp=0,seconds=90,ref_s=0,proposed_s=.7,
                 iou=0,onset=0,offset=0,gates={"m":1},group="a")
        r=p.summary([row],"m")
        self.assertEqual(r["fp_hour"],80)
        self.assertIsNone(r["recall"])
        self.assertEqual(p.bootstrap([row],"m"),[80,80])

    def test_greedy(self):
        self.assertEqual(p.match([(0,1)],[(0,.5),(0,.9)] )[0][0],.9)
        self.assertFalse(p.match([(0,1)],[(0,.49)]))
