import json
from statistics import fmean
from pathlib import Path

for path in ('P1.json', 'P2.json'):
    if not Path(path).exists():
        continue
    rows = json.loads(Path(path).read_text())
    for case in dict.fromkeys(r['case'] for r in rows):
        group = [r for r in rows if r['case']==case]
        print(case, 'truth', fmean(r['truth'] for r in group),
              'min arm', min(r['min_arm'] for r in group),
              'max residual', max(r['max_residual'] or 0 for r in group))
        for key in ('raw','ols','aipw'):
            print(key, *(round(fmean(r[key][k] for r in group),4) for k in group[0][key]))

