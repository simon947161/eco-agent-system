"""Synthetic bucket adapted from #268 water.py. All depths mm."""
import itertools
import math
import random
from functools import lru_cache
from statistics import fmean

SIGNS = (-1,1)
SEEDS = (11,29,47)
CASES = ('observed','randomized','null','hidden','poor','shift')
TOL = 1e-10


def check(ok):
    if not ok:
        raise ValueError('invalid forcing or budget')


def step(s,k,rain,demand,dose,shift=False):
    check(all(type(a) in (int,float) and math.isfinite(a) and a>=0
              for a in (s,k,rain,demand,dose)) and 0<k and s<=k)
    supply = s+rain+dose
    q = max(0,supply-k)
    wet = supply-q
    et = min(wet,demand*(wet/k))
    rate,threshold = (.85,.6) if shift else (.5,.75)
    d = rate*max(0,wet-et-threshold*k)
    end = wet-et-d
    err = abs(end-s-rain-dose+q+et+d)
    check(0<=end<=k and 0<=q<=supply and 0<=et<=min(wet,demand)
          and 0<=d<=wet-et and err<=TOL)
    return end,q,et,d,err


def forcing(z,u,shocks):
    check(len(shocks)==7 and all(v in SIGNS for v in (z,u,*shocks)))
    r = z
    days = []
    for e in shocks:
        r = .6*r+.4*e
        days.append((max(0,5+3*z+4*r+3*u),4-r))
    return tuple(days)


def trajectory(key,days,dose,shift):
    x,_,w = key
    s = start = 50+20*x
    check(len(days)==7 and dose in (0,12))
    q = et = d = err = 0
    for i,(p,a) in enumerate(days):
        s,b,c,f,res = step(s,90+10*w,p,a,0 if i else dose,shift)
        q += b
        et += c
        d += f
        err = max(err,res)
    cumulative = abs(s-start-sum(p for p,_ in days)-dose+q+et+d)
    check(cumulative<=TOL)
    return (s,q,et,d),err,cumulative


def paired(key,u,shocks,dose,shift):
    days = forcing(key[1],u,shocks)
    return tuple(trajectory(key,days,a,shift) for a in (0,dose))


@lru_cache(None)
def conditional(key,dose,shift):
    def effect(worlds):
        return worlds[1][0][0]-worlds[0][0][0]
    return fmean(effect(paired(key,u,e,dose,shift))
                 for u in SIGNS for e in itertools.product(SIGNS,repeat=7))


def sample(case,seed):
    check(case in CASES)
    rng = random.Random(seed)
    dose = 0 if case in ('null','hidden') else 12
    shift = case=='shift'
    rows,truth,ps = [],[],[]
    daily = cumulative = 0
    for _ in range(960):
        x,z,w,u = (rng.choice(SIGNS) for _ in range(4))
        key = x,z,w
        p = {'randomized':.5,'poor':.5+.49*x,'hidden':.5+.35*u}.get(case,.5+.25*x+.1*z)
        t = int(rng.random()<p)
        shocks = tuple(rng.choice(SIGNS) for _ in range(7))
        worlds = paired(key,u,shocks,dose,shift)
        rows.append((key,t,worlds[t][0][0]))
        truth.append(tuple(b-a for a,b in zip(worlds[0][0],worlds[1][0])))
        check(-TOL<=truth[-1][0]<=dose+TOL and abs(sum(truth[-1])-dose)<=TOL)
        daily = max(daily,*(r[1] for r in worlds))
        cumulative = max(cumulative,*(r[2] for r in worlds))
        ps.append(p)
    oracle = dict(dose=dose, daily=daily, cumulative=cumulative, p=[min(ps),max(ps)],
                  effects=list(map(fmean,zip(*truth))),
                  saturated=sum(abs(r[0])<=TOL for r in truth))
    return rows,oracle


def sanity():
    # Preserve parent random draw order, including unused hidden sign.
    means,raw = [],[]
    for seed in SEEDS:
        rng = random.Random(seed)
        delta,arms = [],[[[],[]],[[],[]]]
        for idx in range(1600):
            x,z,w,_ = (rng.choice(SIGNS) for _ in range(4))
            t = int(rng.random()<.5+.25*x+.1*z)
            y = [step(50+20*x,90+10*w,8+6*z,4-z,a)[0] for a in (0,12)]
            delta.append(y[1]-y[0])
            arms[idx%2][t].append(y[t])
        means.append(fmean(delta))
        raw.append(fmean(fmean(a[1])-fmean(a[0]) for a in arms))
    check(abs(fmean(means)-8.192675)<1e-7 and abs(fmean(raw)-24.19310258)<1e-7)
    return fmean(means),fmean(raw)


if __name__=='__main__':
    print('parent paired, raw',sanity())
    for c in CASES:
        stats = [sample(c,s)[1] for s in SEEDS]
        print(c,'max daily/cumulative',*(max(r[k] for r in stats) for k in ('daily','cumulative')),
              'mean effects S Q ET D',*map(fmean,zip(*(r['effects'] for r in stats))))
