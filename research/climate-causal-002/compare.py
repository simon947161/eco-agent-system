import json
import sys
import time
from pathlib import Path
from statistics import fmean, stdev

sys.path.append(str(Path(__file__).resolve().parent))
from physics import CASES, SEEDS, TOL, conditional, sample


def folds(rows):
    for j in (0,1):
        yield rows[1-j::2],rows[j::2]


def estimate(rows, predictor):
    predictions = {'raw':[], 'ols':[], 'aipw':[], 'pfn':[]}
    counts, probs, widths = [],[],[]
    elapsed = 0
    for train,test in folds(rows):
        keys = [r[0] for r in test]
        raw = [fmean(y for _,a,y in train if a==i) for i in (0,1)]
        predictions['raw'].extend([raw[1]-raw[0]]*len(test))
        cells = {}
        for k in sorted(set(keys)):
            arms = [[y for x,a,y in train if x==k and a==i] for i in (0,1)]
            counts.extend(map(len,arms))
            if not any(arms):
                continue
            p = len(arms[1])/sum(map(len,arms))
            probs.append(p)
            if all(arms):
                cells[k] = fmean(arms[0]), fmean(arms[1]), p
        for k,a,y in test:
            if k in cells:
                lo,hi,p = cells[k]
                predictions['ols'].append(hi-lo)
                predictions['aipw'].append(hi-lo+((y-hi)/p if a else -(y-lo)/(1-p)))
        if predictor:
            start = time.perf_counter()
            values,width = predictor(train,keys)
            elapsed += time.perf_counter()-start
            predictions['pfn'].extend(values)
            widths.append(width)
    return predictions,dict(min_arm=min(counts),arm_counts=counts,
                            fitted=[min(probs),max(probs)],treated=sum(a for _,a,_ in rows),
                            pfn_seconds=elapsed), widths


def run(case, seed, predictor):
    start = time.perf_counter()
    rows, oracle = sample(case,seed)
    results,diag,widths = estimate(rows,predictor)
    ordered = [k for _,test in folds(rows) for k,_,_ in test]
    dose = oracle['dose']
    tau = [conditional(k,dose,case=='shift') for k in ordered]
    out = dict(case=case,seed=seed,oracle=oracle,diag=diag)
    def invalid(v):
        return v < -TOL or v > dose+TOL
    for name,v in results.items():
        if len(v)!=len(rows):
            out[name] = 'NOT_RUN' if name=='pfn' else 'EMPTY_ARM'
            continue
        ate = fmean(v)
        err = ate-oracle['effects'][0]
        m = dict(ate=ate,bias=err,absolute=abs(err),ate_fail=invalid(ate))
        if name=='aipw':
            m['width'] = 3.92*stdev(v)/len(v)**.5
        else:
            m.update(pehe=fmean((a-b)**2 for a,b in zip(v,tau,strict=True))**.5,
                     outside=sum(map(invalid,v)),capacity_fail=sum(abs(a)>90+10*k[2]+TOL
                     for a,k in zip(v,ordered)),span=[min(v),max(v)])
        if name=='pfn':
            m['width'] = fmean(widths)
        out[name] = m
    out['seconds'] = time.perf_counter()-start
    return out


if __name__=='__main__':
    predictor = None
    if len(sys.argv)>1:
        from secure import isolate,prepare
        isolate()
        predictor,state = prepare(Path(sys.argv[1]),Path(sys.argv[2]))
        import torch
        print('before',state,file=sys.stderr)
    for case in CASES:
        for seed in SEEDS:
            if predictor:
                torch.manual_seed(seed)
            print(json.dumps(run(case,seed,predictor),allow_nan=False),flush=True)
    if predictor:
        print('after every fold checked',state,file=sys.stderr)
