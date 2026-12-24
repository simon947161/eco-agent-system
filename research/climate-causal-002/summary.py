import json
import sys
from statistics import fmean

with open(sys.argv[1] if len(sys.argv)>1 else 'results.jsonl') as f:
    rows = [json.loads(line) for line in f]
print(len(rows),'runs, total and model seconds',sum(r['seconds'] for r in rows),
      sum(r['diag']['pfn_seconds'] for r in rows))
for c in dict.fromkeys(r['case'] for r in rows):
    g = [r for r in rows if r['case']==c]
    print(c,'oracle',round(fmean(r['oracle']['effects'][0] for r in g),4),
          'min arm',min(r['diag']['min_arm'] for r in g),
          'propensity',min(r['diag']['fitted'][0] for r in g),max(r['diag']['fitted'][1] for r in g))
    for k in ('raw','ols','aipw','pfn'):
        a = [r[k] for r in g if isinstance(r[k],dict)]
        if len(a)!=len(g):
            print(k,'complete',len(a))
            continue
        print(k,*(round(fmean(v.get(metric,0) for v in a),4)
                  if metric in a[0] else '-' for metric in ['ate','bias','absolute','pehe','width']),
              sum(v['ate_fail'] for v in a),sum(v.get('outside',0) for v in a),
              sum(v.get('capacity_fail',0) for v in a))
