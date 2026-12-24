"""Fixed, paired policies. Each action index has the same meaning everywhere."""
import random
from statistics import mean,median
from itertools import product
from physics import DESIGN
from reuse import covariance_check, strength, need

HOLD = [(.6,.32),(1.2,.72),(1,.46),(.8,.61)]
ACTIONS = range(3)


def losses(z,forecast,b,cost):
    factors = (1,.3,.55 if forecast>=.4 else 1)
    return [price*cost+10*(z*factor>=b)
            for price,factor in zip((0,3,1.5),factors)]


def choose(f,k,cost):
    design = [losses(f,f,b,cost) for _,b in list(DESIGN.values())[:3]]
    def best(values):
        return min(ACTIONS,key=values.__getitem__)
    equal=best([mean(row[a] for row in design) for a in ACTIONS])
    robust=best([max(row[a]-min(row) for row in design) for a in ACTIONS])
    split=len({row[0] for row in design})>1
    valid=0<=f<=1 and .4<=k<=1.6
    candidate=robust if split else equal
    return dict(single=best(design[0]),indicator=int(k<.85),equal=equal,robust=robust,
                candidate=candidate if valid else None,no_gate=candidate,
                no_split=equal if valid else None)


def benchmark():
    rows=[]
    for seed in range(252,256):
        rng=random.Random(seed)
        for (k,b),i,w in product(HOLD,range(1,41),(8,32)):
            z=i/40
            scale=(8/w)**.5
            covariance_check([[.08**2*scale**2,0],[0,.12**2*scale**2]],2)
            f=z+rng.gauss(0,.08*scale)
            observed=k+rng.gauss(0,.12*scale)
            for cost in (.5,1,2):
                policies=choose(f,observed,cost)
                actual=losses(z,f,b,cost)
                row=dict(seed=seed,k=k,b=b,z=z,window=w,forecast=f,khat=observed,
                         cost=cost,wait=actual[0],prevent=actual[1],adaptive=actual[2],
                         evidence=strength,**policies)
                rows.append(row)
    summary=[]
    for cost in (.5,1,2,None):
        group=[v for v in rows if cost is None or v['cost']==cost]
        for policy in policies:
            loss,regret=[],[]
            missed=false=refused=0
            for v in group:
                a=v[policy] or 0
                options=[v[key] for key in ('wait','prevent','adaptive')]
                loss.append(options[a])
                regret.append(options[a]-min(options))
                alert=a==1 or (a==2 and v['forecast']>=.4)
                missed+=int(not alert and v['wait']>0)
                false+=int(alert and not v['wait'])
                refused+=int(v[policy] is None)
                need(a in ACTIONS and (0,3,1.5)[a]*v['cost']<=6,'ACTION')
            summary.append(dict(policy=policy,cost=cost,n=len(group),worst=max(loss),
                         median=median(loss),regret=mean(regret),miss=missed,false=false,
                         refused=refused,coverage=1-refused/len(group),feasible=1))
    return rows,summary

