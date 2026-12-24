import csv
import math
import unittest
from collections import Counter
from physics import scalar,DESIGN,box,equilibria,rate
from decision import choose,losses
from reuse import contours,covariance_check,Rejection


class Verify(unittest.TestCase):
    def test_analytic_time(self):
        for k,b in list(DESIGN.values())[:3]:
            # integral of 1/[u(1-u)(1-u/2)]
            def primitive(x):
                u=x/b
                return math.log(u*(2-u)/(1-u)**2)
            truth=(primitive(.2)-primitive(.01))/k
            for h in (.01,.001,.0005):
                hit=scalar(k,b,.2,h,6)[1]
                self.assertTrue(0<=hit-truth<=h)

    def test_states(self):
        for k,b in list(DESIGN.values())[:3]:
            for z in (0,b,2*b):
                self.assertEqual(scalar(k,b,z,.01,4)[0],z)
            self.assertLess(abs(scalar(k,b,b-.01,.01,40)[0]),1e-5)
            self.assertAlmostEqual(scalar(k,b,b+.01,.01,40)[0],2*b,places=5)
        self.assertLess(scalar(.65,.8,.4)[0],.01)
        self.assertAlmostEqual(scalar(1.3,.3,.4)[0],.6,places=6)
        self.assertAlmostEqual(scalar(1,None,-1,.01,4)[0],-math.exp(-4))

    def test_box(self):
        for p in (.9,1,1.1):
            for i,(x,y,f) in enumerate(equilibria(p)):
                self.assertAlmostEqual((2*x-y)/.2,f,places=12)
                self.assertAlmostEqual((p-x)/6,abs(f)*x)
                self.assertAlmostEqual(1-y,abs(f)*y)
                self.assertEqual(rate(x,y,f)>0,i!=1)
            for z in (-.05,.05,.2):
                a=box(p,0,z,.01,10,.01)
                b=box(p,0,z,.005,10,.01)
                self.assertLess(math.dist(a[:2],b[:2]),1e-6)

    def test_independent_reservoir_budget(self):
        # Two equal volumes with opposite restoring targets. Explicit paired fluxes.
        for z in (-.1,.2):
            x,y,_=equilibria(1)[0]
            s=[x+z,-x-z,y,-y]
            def flux(s):
                q=abs(2*(s[0]-s[1])-(s[2]-s[3]))/.8
                return [(target-u)/tau+q*(s[i^1]-u)
                        for i,(u,target,tau) in enumerate(zip(s,[1,-1,1,-1],[6,6,1,1]))]
            def step(d,h):
                return [u+h*v for u,v in zip(s,d)]
            for _ in range(2000):
                a=flux(s)
                b=flux(step(a,.005))
                c=flux(step(b,.005))
                d=flux(step(c,.01))
                s=step([i+2*j+2*k+l for i,j,k,l in zip(a,b,c,d)],.01/6)
                self.assertLess(max(abs(s[0]+s[1]),abs(s[2]+s[3])),1e-12)
            self.assertLess(math.dist(s[::2],box(1,0,z,.01,20,.01)[:2]),1e-10)

    def test_reject(self):
        with self.assertRaises(AssertionError):
            contours([0,1],[1,float('nan')])
        with self.assertRaises(Rejection):
            covariance_check([[1,2],[2,1]],2)

    def test_policy(self):
        self.assertIsNone(choose(1.01,1,1)['candidate'])
        self.assertEqual(losses(.4,.4,.3,1),[10,3,1.5])
        with open('results/possibilities.csv') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),3840)
        for v in rows:
            f,k,c=map(float,(v['forecast'],v['khat'],v['cost']))
            for key,a in choose(f,k,c).items():
                self.assertEqual(v[key],'' if a is None else str(a))

    def test_counts(self):
        for file,n in [('physics',7084),('refinement',11000)]:
            with open('results/'+file+'.csv') as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),n)
            self.assertEqual(len({tuple(v.get(k) for k in
                ['model','P','ramp','z','T','tol']) for v in rows}),n)
            self.assertTrue(all(math.isfinite(float(v['x'])) for v in rows))
