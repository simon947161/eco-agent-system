import csv
import json
import platform
import subprocess
import time
from pathlib import Path
from datetime import datetime,timezone
from physics import sweep,scalar,box,DESIGN,equilibria,rate
from reuse import digest,need,STATE,DESF
from decision import benchmark

start=time.perf_counter()
cpu=time.process_time()
out=Path('results')
out.mkdir(exist_ok=True)
meta=dict(start=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),
          revision=subprocess.check_output(['git','log','-1','--format=%H','--','*.py'],text=True).strip(),
          sources=[STATE,DESF],dt=.01,files={})


def save(name,rows):
    with (out/name).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    meta['files'][name]=dict(rows=len(rows),digest=digest(rows))


def check():
    need(time.perf_counter()-start<900,'TIME_CAP')


rows,metrics=sweep(check)
save('physics.csv',rows)
save('metrics.csv',metrics)
meta.update(unique_paths=len({tuple(v[k] for k in ('model','P','ramp','T','z')) for v in rows}),
            completed=len(rows),failed=0,censored=sum(v['hit'] is None for v in rows),
            max_salt_step_residual=max(v['residual'] or 0 for v in rows))
pairs,summary=benchmark()
save('possibilities.csv',pairs)
save('policies.csv',summary)
save('equilibria.csv',[dict(P=p,x=x,y=y,f=f,rate=rate(x,y,f))
                       for p in (.9,1,1.1) for x,y,f in equilibria(p)])
save('sensitivity.csv',[dict(model=name,h=h,x=x,y=y,hit=t)
    for h in (.02,.01,.005,.001,.0005)
    for name,(x,y,t) in [(n,(x,None,t)) for n,(k,b) in DESIGN.items()
                         for x,t in [scalar(k,b,.2,h,6)]]+
                        [('box',box(1,0,.05,h,6,.01)[:3])]])
meta.update(wall_s=time.perf_counter()-start,cpu_s=time.process_time()-cpu)
(out/'summary.json').write_text(json.dumps(meta,indent=2)+'\n')
print(meta['unique_paths'],meta['completed'],meta['censored'],meta['wall_s'])

