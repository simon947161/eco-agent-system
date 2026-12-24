"""Independent synthetic episodes only."""
import json
import random
import sys
import time
from collections import defaultdict
from statistics import fmean, stdev

P1 = ('random', 'null', 'heterogeneous', 'hidden')


def generate(case, seed, n=1600):
    rng = random.Random(seed)
    rows, truth, residuals, props = [], [], [], []
    for _ in range(n):
        x, z, w, u = (rng.choice((-1, 1)) for _ in range(4))
        p = .5 + .25*x + .1*z
        if case == 'random':
            p = .5
        if case == 'hidden':
            p = .5 + .3*u
        t = int(rng.random() < p)
        if case == 'water':
            from water import simulate
            pair = [simulate(x, z, w, a) for a in (0, 1)]
            y0, y1 = [v[0] for v in pair]
            residuals.extend(abs(v[1]) for v in pair)
        else:
            y0 = 3*x + z + w + rng.gauss(0, 1) + (4*u if case == 'hidden' else 0)
            y1 = y0 + dict(random=2, null=0, heterogeneous=2+x, hidden=0)[case]
        rows.append(((x, z, w), t, (y0, y1)[t]))
        truth.append(y1-y0)
        props.append(p)
    return rows, truth, max(residuals, default=None), [min(props), max(props)]


def estimate(rows):
    outputs = {k: [None]*len(rows) for k in ('raw', 'ols', 'aipw')}
    ps, counts = [], []
    for fold in (0, 1):
        cells = defaultdict(list)
        arms = [[], []]
        for key, a, y in rows[1-fold::2]:
            cells[key, a].append(y)
            arms[a].append(y)
        raw = fmean(arms[1])-fmean(arms[0])
        fits = {}
        for key in {r[0] for r in rows}:
            zero, one = cells[key, 0], cells[key, 1]
            if not zero or not one:
                raise ValueError('empty training arm')
            counts.extend((len(zero), len(one)))
            p = len(one)/(len(zero)+len(one))
            ps.append(p)
            fits[key] = fmean(zero), fmean(one), p
        for i in range(fold, len(rows), 2):
            key, a, y = rows[i]
            lo, hi, p = fits[key]
            outputs['raw'][i] = raw
            outputs['ols'][i] = hi-lo
            outputs['aipw'][i] = hi-lo + ((y-hi)/p if a else -(y-lo)/(1-p))
    return outputs, [min(ps), max(ps)], min(counts)


def run(case, seed):
    start = time.perf_counter()
    rows, tau, residual, props = generate(case, seed)
    estimates, support, smallest = estimate(rows)
    result = dict(case=case, seed=seed, truth=fmean(tau), true_p=props,
                  fitted_p=support, min_arm=smallest, max_residual=residual,
                  treated=sum(r[1] for r in rows), CausalPFN='NOT_RUN')
    for name, values in estimates.items():
        ate = fmean(values)
        error = ate-fmean(tau)
        metric = dict(ate=ate, signed=error, absolute=abs(error))
        if name == 'aipw':
            metric['width95'] = 3.92*stdev(values)/len(values)**.5
        else:
            metric['pehe'] = fmean((a-b)**2 for a,b in zip(values,tau,strict=True))**.5
        result[name] = metric
    result['seconds'] = time.perf_counter()-start
    return result


if __name__ == '__main__':
    cases = {'P1': P1, 'P2': ('water',)}[sys.argv[1]]
    print(json.dumps([run(c,s) for c in cases for s in (11,29,47)], indent=2))

