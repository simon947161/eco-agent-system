"""APC offline experiments. The default output never replaces submitted evidence."""
import argparse
import csv
import gzip
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import platform
import random
import subprocess
import time
from datetime import datetime, timezone
from kernel import METHODS, evaluate, background
from bridge import LAB,DESF,P1

HERE = Path(__file__).resolve().parent


def dump(path, data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8')


def csv_text(rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return s.getvalue()


def cases(config):
    axes = ('truth','shock','rate','noise','price')
    for seed in range(config['seed_start'],config['seed_start']+config['seeds']):
        for v in itertools.product(*(config[k] for k in ('truth','shocks','rates','noise','price'))):
            yield dict(seed=seed,**dict(zip(axes,v)),**{k:config[k] for k in ('budget','damage','risk')})


def strata(c):
    return ['all',c['truth'],'price='+str(c['price']),'noise='+str(c['noise']),
            'rate='+str(c['rate']),'high_shock' if c['shock']>.55 else 'ordinary_shock']


def summarize(records):
    groups={}
    for c,rows in records:
        for key in strata(c):
            for row in rows:
                groups.setdefault((key,row['method']),[]).append(row)
    result=[]
    for (key,method),rows in groups.items():
        n=len(rows)
        losses=sorted(r['loss'] for r in rows)
        tail=losses[-math.ceil(.05*n):]
        result.append(dict(group=key,method=method,n=n,total=sum(losses),mean=sum(losses)/n,
                           worst=losses[-1],cvar95=sum(tail)/len(tail),
                           **{k:sum(r[k] for r in rows)/n for k in ('regret','delay','info','direct')},
                           **{k:sum(r[k] for r in rows) for k in
                              ('event','missed','false','reversible','irreversible','untreated')},
                           **{a:sum(r['first']==a for r in rows)
                              for a in ('wait','reverse','commit','sample','review')}))
    return result


def verdict(records,summary):
    pooled={r['method']:r for r in summary if r['group']=='all'}
    best=min(METHODS[:5],key=lambda k:pooled[k]['regret'])
    seeds={}
    differences={}
    for c,rows in records:
        block=seeds.setdefault(c['seed'],[[] for _ in range(5)])
        for i in range(5):
            block[i].append(rows[5]['loss']-rows[i]['loss'])
        for i,j in [(1,2),(5,1),(5,2)]+[(5,k) for k in range(6,10)]:
            keys=['first'] if j<6 else ['first','second']
            pair=METHODS[i]+' vs '+METHODS[j]
            differences[pair]=differences.get(pair,0)+int(any(rows[i][k]!=rows[j][k] for k in keys))
    blocks=[[sum(d)/len(d) for d in group] for group in seeds.values()]
    rng=random.Random(881103)
    draws=[[] for _ in range(5)]
    for _ in range(2000):
        sampled=rng.choices(blocks,k=len(blocks))
        for d,col in zip(draws,zip(*sampled)):
            d.append(sum(col)/len(col))
    intervals={k:[sorted(d)[49],sorted(d)[1949]] for k,d in zip(METHODS,draws)}
    a,b=pooled['apc'],pooled[best]
    separated={k:v>=.01*len(records) for k,v in differences.items()}
    if not all(separated[k] for k in ('equal vs minimax','apc vs equal','apc vs minimax')):
        label='NON_IDENTIFIABLE'
    elif (a['regret']<=.95*b['regret'] and all(hi<0 for lo,hi in intervals.values())
          and a['worst']<=b['worst'] and a['cvar95']<=b['cvar95']):
        label='SUPPORT'
    elif intervals[best][0]>0:
        label='NEGATIVE_EVIDENCE'
    else:
        label='NOT_SUPPORTED'
    return dict(n=len(records),best=best,verdict=label,paired_intervals=intervals,
                changed=differences,identified=separated)


def batch(config,out):
    wall=time.perf_counter()
    cpu=time.process_time()
    inputs=list(cases(config))
    if len(inputs)>10000 or len({tuple(c.values()) for c in inputs})!=len(inputs):
        raise ValueError('invalid grid')
    receipt=dict(start=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),
                 revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=HERE,text=True).strip(),
                 inputs=config,dependencies=[LAB,DESF,P1],background=background(),expected=len(inputs))
    records=[]
    raw=out/'actions.csv.gz'
    try:
        with raw.open('wb') as file, gzip.GzipFile(filename='',fileobj=file,mode='wb',mtime=0,compresslevel=5) as gz, io.TextIOWrapper(gz,encoding='utf8',newline='') as stream:
            for i,c in enumerate(inputs):
                if time.perf_counter()-wall>1800:
                    raise TimeoutError('1800s cap')
                d=evaluate(c)
                for r in d['rows']:
                    v=dict(case=i,**c,forecast=d['forecast'],innovation=d['innovation'],**r)
                    if not i and r['method']==METHODS[0]:
                        writer=csv.DictWriter(stream,fieldnames=list(v),lineterminator='\n')
                        writer.writeheader()
                    writer.writerow(v)
                records.append((c,d['rows']))
        summary=summarize(records)
        (out/'metrics.csv').write_bytes(csv_text(summary).encode())
        result=verdict(records,summary)
        dump(out/'verdict.json',result)
        receipt.update(status='COMPLETE',failed=0,raw_sha256=hashlib.sha256(raw.read_bytes()).hexdigest())
        print(result)
    except Exception as exc:
        receipt.update(status='PARTIAL',error=repr(exc),next_case=len(records))
        raise
    finally:
        receipt.update(completed=len(records),wall_s=time.perf_counter()-wall,
                       cpu_s=time.process_time()-cpu,end=datetime.now(timezone.utc).isoformat())
        dump(out/'receipt.json',receipt)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['run','case','serve'])
    parser.add_argument('--config',type=Path)
    parser.add_argument('--out',type=Path,default=HERE/'local-output')
    parser.add_argument('--port',type=int,default=8766)
    args=parser.parse_args()
    if args.mode=='serve':
        from workbench import serve
        serve(args.port)
    else:
        path=args.config or HERE/('benchmark.json' if args.mode=='run' else 'dev.json')
        config=json.loads(path.read_text(encoding='utf-8-sig'))
        args.out.mkdir(exist_ok=False,parents=True)
        if args.mode=='run':
            batch(config,args.out)
        else:
            result=evaluate(config,True)
            dump(args.out/'case.json',result)
            (args.out/'case.csv').write_bytes(csv_text([{k:v for k,v in r.items()
                if not isinstance(v,(list,dict))} for r in result['rows']]).encode())
            print(args.out)
