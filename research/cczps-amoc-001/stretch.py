"""Exploratory refinement after primary evaluation. No policy edits."""
import csv
import json
import time
import subprocess
from collections import Counter
from datetime import datetime,timezone
from physics import box,scalar,DESIGN
from reuse import need,digest

start=time.perf_counter()
cpu=time.process_time()
counts=Counter()
records=[]
for name,p,r in ([(n,1,0) for n in DESIGN]+
                 [('box',p,r) for p in (.9,1.1) for r in (0,1,5)]+[('box',1,0)]):
    for i in range(1000):
        z=(2*i-999)/1000
        need(time.perf_counter()-start<900,'TIME_CAP')
        if name=='box':
            x,y,t,_=box(p,r,z,.01,12,.01)
        else:
            x,t=scalar(*DESIGN[name],z,.01,12)
            y=None
        records.append([name,p,r,z,x,y,t])
        counts[(name,p,r,t is None)]+=1
need(len(set(tuple(a[:4]) for a in records))==len(records),'DUPLICATE')
with open('results/refinement.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['model','P','ramp','z','x','y','hit'])
    w.writerows(records)
with open('results/refinement.json','w') as f:
    json.dump(dict(T=12,tol=.01,dt=.01,completed=len(records),failed=0,
        censored=sum(n for key,n in counts.items() if key[-1]),digest=digest(records),
        cpu_s=time.process_time()-cpu,wall_s=time.perf_counter()-start,
        end=datetime.now(timezone.utc).isoformat(),
        revision=subprocess.check_output(['git','log','-1','--format=%H','--','stretch.py'],text=True).strip()),f,indent=2)
    f.write('\n')

