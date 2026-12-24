"""Independent outcome/accounting check. No kernel imports. Run without -O."""
import csv
import gzip
import hashlib
import json
import math
import random
import sys
from collections import defaultdict
from itertools import groupby, product
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv)>1 else 'results')
meta=json.loads((ROOT/'receipt.json').read_text())
raw=ROOT/'actions.csv.gz'
assert hashlib.sha256(raw.read_bytes()).hexdigest()==meta['raw_sha256']
config=json.loads(Path('benchmark.json').read_text())
assert config==meta['inputs']
offset=sum(60-v for v in meta['background']['water'])/1000
assert abs(offset-meta['background']['offset'])<1e-12
names='single equal minimax robust voi apc no_split no_gate no_acquisition no_feedback'.split()
tape={}
sums=defaultdict(list)
diff=defaultdict(int)
errors=[]
seen=set()
pairs=json.loads((ROOT/'verdict.json').read_text())['changed']


def advance(x,m,a):
    u=max(0,x+{'reverse':.45*r-.1,'commit':.1*r-.22}.get(a,r))
    if model=='fold':
        # Centered logistic solution for v = x/.56 - 1, dv/dt=.45v(1-v²).
        v=u/.56-1
        return .56*(1+v/math.sqrt(v*v+(1-v*v)*math.exp(-.45))),0
    if model=='store':
        return u*82/100,0
    if model=='lag':
        return (.66*u+.60*m,.35*u+.65*m)
    assert model=='pulse'
    return .74*u+(.3 if u>.52 else 0),0


with gzip.open(raw,'rt') as source:
    for i,group in groupby(csv.DictReader(source),key=lambda v:v['case']):
        rows=list(group)
        assert [v['method'] for v in rows]==names
        v=rows[0]
        seed=int(v['seed'])
        model=v['truth']
        shock,r,noise,price=[float(v[k]) for k in ('shock','rate','noise','price')]
        key=seed,model,shock,r,noise,price
        assert key not in seen and int(i)==len(seen)
        seen.add(key)
        rng=random.Random(f'{seed}/{shock}/{r}/{noise}')
        forecast=max(0,shock+rng.gauss(0,noise))
        z=rng.gauss(0,1)
        costs=dict(wait=0,reverse=1.15,commit=3.4,sample=price,review=1.6*price)
        paths={}
        for a,cost in costs.items():
            x,m=advance(shock+offset,0,a)
            for b in (['commit'] if a=='commit' else ['wait','reverse','commit']):
                direct=cost+(0 if a=='commit' else costs[b])
                if direct>6:
                    continue
                y,_=advance(x,m,b)
                delay=max(0,5*x-2.25)
                paths[a,b]=x,y,direct,delay,direct+delay+12*(y>=.62)
        best=min(t[-1] for t in paths.values())
        untreated=paths['wait','wait'][1]>=.62
        decisions={}
        for row in rows:
            a,b=row['first'],row['second']
            method=row['method']
            decisions[method]=(a,b)
            x,y,direct,delay,loss=paths[a,b]
            sigma=noise*dict(sample=.6,review=.25).get(a,2)
            high=x+sigma*z>=.48
            assert int(row['signal'])==high and b==row['high' if high else 'low']
            alert=bool({'reverse','commit'} & {a,b})
            expected=dict(x1=x,x2=y,direct=direct,delay=delay,loss=loss,oracle=best,
                          regret=loss-best,forecast=forecast,innovation=z,event=y>=.62,
                          info=costs[a] if a in ('sample','review') else 0,
                          untreated=untreated,missed=untreated and not alert,
                          false=alert and not untreated,sd=sigma)
            error=max(abs(float(row[k])-q) for k,q in expected.items())
            errors.append(error)
            assert error<1e-7,(i,method,error)
            # Identical public contexts give identical first decisions and contingent plans.
            context=seed,shock,r,noise,price,method
            decision=a,row['low'],row['high']
            assert tape.setdefault(context,decision)==decision
            sums[method].append((loss,loss-best))
        for pair in pairs:
            l,h=pair.split(' vs ')
            n=2 if h.startswith('no_') else 1
            diff[pair]+=decisions[l][:n]!=decisions[h][:n]

assert seen==set(product(range(620731,620763),config['truth'],config['shocks'],
                         config['rates'],config['noise'],config['price']))
assert dict(diff)==pairs
with (ROOT/'metrics.csv').open() as src:
    for row in csv.DictReader(src):
        if row['group']!='all':
            continue
        data=sums[row['method']]
        losses=sorted(v[0] for v in data)
        n=math.ceil(.05*len(losses))
        for key,value in dict(total=sum(losses),worst=max(losses),cvar95=sum(losses[-n:])/n,
                              regret=sum(v[1] for v in data)/len(data)).items():
            assert abs(float(row[key])-value)<1e-5
print('PASS cases',len(seen),'paths',len(errors),'max absolute per-path error',max(errors))
print('PASS action contrasts',dict(diff))
print('PASS public-plan invariance, raw hash, pooled totals/regret/max/tail')
