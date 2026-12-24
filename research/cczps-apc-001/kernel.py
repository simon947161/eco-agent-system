"""APC v0.1. Public planning and private evaluation have separate inputs."""
from dataclasses import dataclass
from math import erfc, sqrt, isfinite
from functools import lru_cache
import random
from bridge import background, runtime

MODELS = ('fold','store','lag')
ACTIONS = ('wait','reverse','commit','sample','review')
METHODS = ('single','equal','minimax','robust','voi','apc',
           'no_split','no_gate','no_acquisition','no_feedback')
BOUNDARY = .62


@dataclass(frozen=True)
class Public:
    forecast: float
    rate: float
    noise: float
    price: float
    budget: float = 6
    damage: float = 12
    risk: float = .4

    @property
    def costs(self):
        return (0,1.15,3.4,self.price,1.6*self.price)


@lru_cache(maxsize=16384)
def step(model, x, memory, rate, action):
    u = max(0, x + rate*(1,.45,.1,1,1)[action] - (0,.1,.22,0,0)[action])
    if model == 'fold':
        return runtime.scalar(.9,.56,u,.01,.5)[0], 0
    if model == 'store':
        return .82*u, 0
    if model == 'lag':
        return .66*u+.6*memory, .65*memory+.35*u
    if model == 'pulse':
        return .74*u+.30*(u>.52), 0
    raise ValueError(model)


def allowed(p, a):
    if a == 2:
        return (2,)
    return tuple(b for b in range(3) if p.costs[a]+p.costs[b]<=p.budget)


def sd(p,a):
    return p.noise*(2,2,2,.6,.25)[a]


def paths(p, model, start):
    """Each row is a feasible action pair and its complete loss."""
    result = {}
    for a,cost in enumerate(p.costs):
        if cost>p.budget:
            continue
        x,m = step(model,start,0,p.rate,a)
        delay = 5*max(0,x-.45)
        for b in allowed(p,a):
            y,_ = step(model,x,m,p.rate,b)
            direct = cost + (0 if a==2 else p.costs[b])
            loss = direct+delay+p.damage*(y>=BOUNDARY)
            result[a,b] = (x,y,direct,delay,loss)
    return result


def space(p):
    """Only forecast and public controls enter the possibility set."""
    worlds = [(name,max(0,p.forecast+i*p.noise)+background()['offset'])
              for name in MODELS for i in (-1,0,1)]
    tables = [paths(p,*w) for w in worlds]
    losses = {pair:[t[pair][-1] for t in tables] for pair in tables[0]}
    signals = {}
    for a,b in losses:
        if a not in signals:
            signals[a] = [[.5*erfc(sign*(t[a,b][0]-.48)/(sqrt(2)*sd(p,a)))
                           for t in tables] for sign in (1,-1)]
    return worlds,tables,losses,signals


def mean_weighted(v,w):
    return sum(x*y for x,y in zip(v,w))/sum(w)


def scoring(method, likelihood, sigma, floor, risk):
    weights = [max(1e-100,q) for q in likelihood]
    if method in ('apc','no_split','no_acquisition') and sigma>.2:
        weights = [sqrt(q) for q in weights]
    cut = .05*max(weights)
    plausible = [i for i,q in enumerate(weights) if q>=cut]
    groups = [i for i in (0,3,6) if max(weights[i:i+3])>=cut]

    def score(v):
        if method=='single':
            return mean_weighted(v[:3],weights[:3])
        if method=='equal':
            return sum(mean_weighted(v[i:i+3],weights[i:i+3]) for i in (0,3,6))/3
        if method=='minimax':
            return max(v[i]-floor[i] for i in plausible)
        if method=='robust':
            return max(v[i] for i in plausible)
        avg = mean_weighted(v,weights)
        if method in ('voi','no_split'):
            return avg
        worst = max(mean_weighted(v[i:i+3],weights[i:i+3]) for i in groups)
        return (1-risk)*avg+risk*worst
    return score,weights


def replan(p,method,space_data,a,signal):
    _,_,losses,signals = space_data
    lk = signals[a][signal] if method!='no_feedback' else [1]*9
    options = allowed(p,a)
    floor = list(map(min,zip(*(losses[a,b] for b in options))))
    score,w = scoring(method,lk,sd(p,a),floor,p.risk)
    values = {b:score(losses[a,b]) for b in options}
    return min(values,key=values.get),values,[q/sum(w) for q in w]


def plan(p,method,data):
    if method not in METHODS:
        raise ValueError(method)
    _,_,losses,signals = data
    floor = list(map(min,zip(*losses.values())))
    score,_ = scoring(method,[1]*9,0,floor,p.risk)
    values,branches = {},{}
    for a,(low,high) in signals.items():
        if method=='no_acquisition' and a>=3:
            continue
        l,h = [replan(p,method,data,a,s)[0] for s in (0,1)]
        branches[a]=(l,h)
        v = [pl*x+ph*y for pl,ph,x,y in zip(low,high,losses[a,l],losses[a,h])]
        values[a]=score(v)
    return min(values,key=values.get),values,branches


def public_case(seed,truth,shock,rate,noise,price,**settings):
    # Truth identity is excluded even from RNG key. Common random numbers.
    rng = random.Random(f'{seed}/{shock}/{rate}/{noise}')
    p = Public(max(0,shock+rng.gauss(0,noise)),rate,noise,price,**settings)
    return p,rng.gauss(0,1)


def evaluate(case, detailed=False, override=None):
    """Offline simulator. Optional counterfactual feedback only for interactive use."""
    p,z = public_case(**case)
    data = space(p)
    worlds,tables,losses,signals = data
    truth = paths(p,case['truth'],case['shock']+background()['offset'])
    oracle = min(v[-1] for v in truth.values())
    untreated = truth[0,0][1]>=BOUNDARY
    rows=[]
    for method in METHODS:
        a,values,branches = plan(p,method,data)
        x1 = truth[a,allowed(p,a)[0]][0]
        bit = int(x1+z*sd(p,a)>=.48) if override is None else override
        b,posterior_scores,w = replan(p,method,data,a,bit)
        runtime.need(b==branches[a][bit],'BRANCH_MISMATCH')
        x,y,direct,delay,loss = truth[a,b]
        intervention = a in (1,2) or b in (1,2)
        base = min(v for i,v in values.items() if i<3)
        row = dict(method=method,first=ACTIONS[a],second=ACTIONS[b],
                   low=ACTIONS[branches[a][0]],high=ACTIONS[branches[a][1]],
                   signal=bit,sd=sd(p,a),x1=x,x2=y,direct=direct,delay=delay,
                   info=p.costs[a] if a>=3 else 0,loss=loss,oracle=oracle,
                   regret=loss-oracle,event=int(y>=BOUNDARY),untreated=int(untreated),
                   missed=int(untreated and not intervention),false=int(not untreated and intervention),
                   reversible=int(1 in (a,b)),irreversible=int(2 in (a,b)),
                   first_score=values[a],second_score=posterior_scores[b],
                   sample_value=base-values[3] if 3 in values else None,
                   review_value=base-values[4] if 4 in values else None)
        runtime.need(isfinite(loss) and direct<=p.budget and loss>=oracle,'INVALID_LOSS')
        if detailed:
            row.update(scores={ACTIONS[i]:v for i,v in values.items()},
                       feedback_scores={ACTIONS[i]:v for i,v in posterior_scores.items()},
                       hypotheses=[dict(model=name,start=start,x1=t[a,b][0],x2=t[a,b][1],
                                        risk=int(t[a,b][1]>=BOUNDARY),support=q,
                                        likelihood=signals[a][bit][i],loss=t[a,b][-1])
                                   for i,((name,start),t,q) in enumerate(zip(worlds,tables,w))])
        rows.append(row)
    return dict(case=case,forecast=p.forecast,innovation=z,background=background(),
                boundary=BOUNDARY,override=override,rows=rows)
