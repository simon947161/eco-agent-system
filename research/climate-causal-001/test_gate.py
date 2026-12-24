import unittest
from itertools import product
from experiment import generate, estimate, run, P1
from water import simulate


class Gate(unittest.TestCase):
    def test_mass(self):
        for x,z,w,a in product((-1,1),(-1,1),(-1,1),(0,1)):
            end, err, et, q, d = simulate(x,z,w,a)
            cap = 90+10*w
            supply = 50+20*x+8+6*z+12*a
            self.assertTrue(0 <= end <= cap and 0 <= et <= 4-z)
            self.assertTrue(0 <= q <= supply and 0 <= d <= supply-q-et)
            self.assertAlmostEqual(end+et+q+d,supply,delta=1e-10)
            self.assertLessEqual(abs(err),1e-10)
        self.assertEqual(simulate(1,1,-1,1)[0],simulate(1,1,-1,0)[0])

    def test_split(self):
        rows = generate('null',11)[0]
        before = estimate(rows)[0]
        key,t,y = rows[0]
        rows[0] = key,t,y+100
        after = estimate(rows)[0]
        for name in ('ols','raw'):
            self.assertEqual(before[name][::2],after[name][::2])
        with self.assertRaises(ValueError):
            estimate([((i%2,),i%2,1) for i in range(10)])

    def test_controls(self):
        for case in P1+('water',):
            for s in (11,29,47):
                r = run(case,s)
                self.assertGreater(r['min_arm'],0)
                self.assertEqual(r['CausalPFN'],'NOT_RUN')
                if case in ('null','hidden'):
                    self.assertEqual(r['truth'],0)
                if case=='hidden':
                    self.assertGreater(r['aipw']['absolute'],3)
                if case=='water':
                    self.assertTrue(0 < r['truth'] < 12)


if __name__ == '__main__':
    unittest.main()

