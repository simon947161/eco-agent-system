import json
from pathlib import Path
import unittest
from kernel import (public_case, step, paths, space, METHODS, plan, evaluate,
                    background, runtime, allowed, scoring, Public)

DEV = json.loads(Path(__file__).with_name('dev.json').read_text())


class Tests(unittest.TestCase):
    def test_ports_and_closure(self):
        bg = background()
        self.assertLess(bg['closure']['water_residual_kg_m2'],1e-8)
        self.assertLess(bg['closure']['energy_residual_j_m2'],1e-5)
        self.assertEqual(len(bg['diagnostic']),2)
        self.assertGreater(bg['offset'],0)
        with self.assertRaises(runtime.Rejection):
            runtime.initial_state(dict(runtime.default_config(),fault='unit'))

    def test_dynamics(self):
        self.assertAlmostEqual(step('fold',.56,0,0,0)[0],.56)
        self.assertLess(step('fold',.51,0,0,0)[0],.51)
        self.assertGreater(step('fold',.61,0,0,0)[0],.61)
        self.assertAlmostEqual(step('store',.4,0,.1,0)[0],.41)
        self.assertAlmostEqual(step('lag',.4,.1,.1,0)[0],.39)
        self.assertAlmostEqual(step('pulse',.5,0,.1,0)[0],.744)
        for x in (.1,.29,.82,1.37):
            self.assertAlmostEqual(step('fold',x,0,0,0)[0],
                                   runtime.scalar(.9,.56,x,.001,.5)[0],places=7)

    def test_no_leak(self):
        p,z = public_case(**DEV)
        self.assertEqual((p,z),public_case(**dict(DEV,truth='pulse')))
        runs = [evaluate(dict(DEV,truth=t),True,bit) for t in ('lag','pulse') for bit in (0,1)]
        for group in zip(*(d['rows'] for d in runs)):
            for r in group:
                self.assertEqual(r['scores'],group[0]['scores'])
                self.assertEqual(r['second'],r['high' if r['signal'] else 'low'])
            self.assertEqual(group[0]['feedback_scores'],group[2]['feedback_scores'])

    def test_payments(self):
        p,_=public_case(**DEV)
        t=paths(p,'store',.42)
        self.assertEqual(t[2,2][2],3.4)
        self.assertEqual(t[1,1][2],2.3)
        self.assertNotIn((2,0),t)
        self.assertAlmostEqual(t[4,2][2],.35*1.6+3.4)
        for a,b in t:
            x,y,c,d,l=t[a,b]
            self.assertAlmostEqual(l,c+5*max(0,x-.45)+12*(y>=.62))
        self.assertEqual(allowed(Public(.2,.1,.1,1,budget=2),1),(0,))

    def test_planner(self):
        p,_=public_case(**DEV)
        data=space(p)
        for low,high in data[3].values():
            for l,h in zip(low,high):
                self.assertAlmostEqual(l+h,1)
        for method in METHODS:
            a,v,branches=plan(p,method,data)
            self.assertEqual(v[a],min(v.values()))
            self.assertEqual(len(v),3 if method=='no_acquisition' else 5)
            if method=='no_feedback':
                self.assertTrue(all(l==h for l,h in branches.values()))
        # Exhaust all contingent trees for exact expected-loss comparator.
        _,values,_=plan(p,'voi',data)
        for a,(low,high) in data[3].items():
            best=min(sum(low[i]*t[a,l][-1]+high[i]*t[a,h][-1]
                         for i,t in enumerate(data[1]))/9
                     for l in allowed(p,a) for h in allowed(p,a))
            self.assertAlmostEqual(values[a],best)

    def test_regret_and_gate(self):
        v = [0]*6+[9]*3
        for method,expected in [('equal',3),('minimax',8),('robust',9),('apc',5.4)]:
            self.assertAlmostEqual(scoring(method,[1]*9,0,[1]*9,.4)[0](v),expected)
        lk=[1]*6+[.01]*3
        self.assertGreater(scoring('apc',lk,.3,[0]*9,.4)[0](v),
                           scoring('no_gate',lk,.3,[0]*9,.4)[0](v))

    def test_oracle(self):
        for row in evaluate(DEV,True)['rows']:
            self.assertAlmostEqual(sum(v['support'] for v in row['hypotheses']),1)
            self.assertGreaterEqual(row['regret'],0)
            self.assertLessEqual(row['direct'],6)
