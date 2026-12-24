"""Reconstruct the design-world evidence without rerunning or tuning policies."""
import csv
from collections import Counter
from decision import DESIGN,losses
from reuse import need

counts=Counter()
with open('results/possibilities.csv') as src, open('results/design.csv','w',newline='') as dst:
    w=csv.writer(dst,lineterminator='\n')
    w.writerow(['case','model','b','wait','prevent','adaptive','split','valid'])
    for i,row in enumerate(csv.DictReader(src),1):
        f,k,c=map(float,(row['forecast'],row['khat'],row['cost']))
        valid=0<=f<=1 and .4<=k<=1.6
        options=[(n,b,losses(f,f,b,c)) for n,(_,b) in DESIGN.items() if b]
        split=len({a[0] for _,_,a in options})>1
        for n,b,a in options:
            w.writerow([i,n,b,*a,int(split),int(valid)])
        counts['split']+=split
        counts['equal_vs_robust']+=row['equal']!=row['robust']
        counts['candidate_vs_no_split']+=row['candidate']!=row['no_split']
        counts['invalid']+=not valid
        need(valid==bool(row['candidate']),'REFUSAL_MISMATCH')
        for policy in ('single','indicator','equal','robust','candidate','no_gate','no_split'):
            a=int(row[policy] or 0)
            loss=float(row[('wait','prevent','adaptive')[a]])
            counts[policy+'_events']+=loss>=10
print(dict(counts))
