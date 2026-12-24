import unittest
from compare import folds, estimate
from physics import *


class Gate(unittest.TestCase):
    def test_parent(self):
        sanity()

    def test_invalid(self):
        for x in (None,-1,float('nan'),float('inf')):
            with self.assertRaises(ValueError):
                step(20,80,x,4,0)
        with self.assertRaises(ValueError):
            forcing(1,1,[1]*6)
        with self.assertRaises(ValueError):
            step(90,80,1,2,0)

    def test_saturation_identity_pairing(self):
        self.assertEqual(step(70,80,14,3,12)[0],step(70,80,14,3,0)[0])
        key = (-1,-1,1)
        days = forcing(-1,-1,[-1]*7)
        for shift in (False,True):
            a,b = paired(key,-1,[-1]*7,12,shift)
            self.assertEqual(a,trajectory(key,days,0,shift))
            self.assertEqual(b,trajectory(key,days,12,shift))
            self.assertGreater(b[0][0],a[0][0])
            self.assertEqual(paired(key,-1,[-1]*7,0,shift),(a,a))

    def test_budget_and_replay(self):
        for c in CASES:
            for seed in SEEDS:
                r,o = sample(c,seed)
                self.assertLessEqual(max(o['daily'],o['cumulative']),TOL)
                self.assertAlmostEqual(sum(o['effects']),o['dose'],delta=TOL)
                self.assertEqual((r,o),sample(c,seed))

    def test_leakage(self):
        rows,_ = sample('observed',11)
        remaining = set(map(id,rows))
        def audit(train,query):
            self.assertTrue(all(len(x)==3 and set(x)<=set(SIGNS) for x in query))
            return [0]*len(query),0
        for train,test in folds(rows):
            self.assertTrue(set(map(id,train)).isdisjoint(map(id,test)))
            remaining.difference_update(map(id,test))
        self.assertFalse(remaining)
        a = estimate(rows,audit)[0]
        x,t,y = rows[0]
        rows[0] = x,t,y+100
        b = estimate(rows,audit)[0]
        for k in ('ols','raw'):
            self.assertEqual(a[k][:480],b[k][:480])


if __name__=='__main__':
    unittest.main()
