"""Offline #269. With two input directories rebuild daily evidence, else replay it."""
import csv
import gzip
import hashlib
import json
import math
import random
import statistics as stats
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

START = date(2015, 1, 1)
ORIGIN = datetime(2014, 12, 30)
DATES = [(START+timedelta(days=i)).isoformat() for i in range(3653)]
VARS = ['TMAX','TMIN','PRCP']
SEASONS = ['DJF','MAM','JJA','SON']
MODES = ['T_UTC','T_MEAN','T_10','T_11','P_UTC','P_10','P_11']
FIELDS = ['site','date','max10','min10','p10','flags','utc20','sum24_10',
          't10_20','t11_20','utcP10','p10_10','p11_10']


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def checked(path, rec):
    b = path.read_bytes()
    need(len(b)==rec['bytes'] and hashlib.sha256(b).hexdigest()==rec['sha256'], path.name)
    return b


def station(rows, sid):
    values, reasons, seen = {}, {}, set()
    for site, stamp, var, raw, m, q, source, clock in rows:
        need(site==sid, 'station')
        d = datetime.strptime(stamp,'%Y%m%d').date()
        need(d.strftime('%Y%m%d')==stamp,'date')
        if var not in VARS or not 2015<=d.year<=2024:
            continue
        key = (d.isoformat(),var)
        need(key not in seen, 'duplicate')
        seen.add(key)
        v = int(raw)
        if source!='a' or m or q or v==-9999 or (var=='PRCP' and v<0):
            reasons[key] = 'invalid:'+source+':'+m+':'+q
        else:
            values[key] = v
    for day in DATES:
        hi,lo,rain = [values.get((day,k)) for k in VARS]
        flags = [k+':'+reasons.get((day,k),'absent') for k in VARS if (day,k) not in values]
        if hi is not None and lo is not None and hi<lo:
            hi=lo=None
            flags.append('inversion')
        yield [sid,day,hi,lo,rain,'|'.join(flags) or 'OK']


def units(d, cell):
    need([d[k] for k in ('latitude','longitude','elevation')]==cell,'cell')
    need(d['utc_offset_seconds']==0 and d['timezone']=='GMT','time')
    need(d['hourly_units']==dict(time='iso8601',temperature_2m='°C',precipitation='mm'),'units')


def hourly(data, cell):
    units(data, cell)
    h = data['hourly']
    n = 3656*24
    need(all(len(h[k])==n for k in ('time','temperature_2m','precipitation')), 'length')
    for i,s in enumerate(h['time']):
        need(s==(ORIGIN+timedelta(hours=i)).isoformat(timespec='minutes'),'hour sequence')
    def tenths(x):
        need(type(x) in (float,int) and math.isfinite(x) and x*10==round(x*10),'finite tenths')
        return round(10*x)
    t,p = [list(map(tenths,h[k])) for k in ('temperature_2m','precipitation')]
    need(min(p)>=0,'negative rain')
    return t,p


def windows(t,p,i):
    # i is midnight of label D. T samples [a,b), P endpoints (a,b].
    def assumed(offset):
        c=i+9-offset
        return max(t[c:c+24])+min(t[c-24:c]),sum(p[c-23:c+1])
    day=t[i:i+24]
    a,b=assumed(10)
    c,d=assumed(11)
    return [max(day)+min(day),sum(day),a,c,sum(p[i+1:i+25]),b,d]


def write(name, rows):
    with open(name,'w',newline='',encoding='utf8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerows(rows)


def build(sid, meta, src, grid):
    raw=checked(Path(src)/(sid+'.csv.gz'),meta['station'])
    t,p=hourly(json.loads(checked(Path(grid)/(sid[-3:]+'.json'),meta['era'])),meta['cell'])
    stream=csv.reader(gzip.decompress(raw).decode('ascii').splitlines())
    out=[row+windows(t,p,48+24*i) for i,row in enumerate(station(stream,sid))]
    write(sid+'_daily.csv',[FIELDS]+out)


def season(month):
    return SEASONS[(int(month[-2:])%12)//3]


def monthly(sid):
    with open(sid+'_daily.csv',encoding='utf8') as f:
        reader=csv.DictReader(f)
        days=list(reader)
        need(reader.fieldnames==FIELDS and [r['date'] for r in days]==DATES and
             all(r['site']==sid for r in days),'daily key')
    months=[]
    for month in sorted({d[:7] for d in DATES}):
        group=[r for r in days if r['date'][:7]==month]
        n=len(group)
        a,b,p=[sum(bool(r[k]) for r in group) for k in FIELDS[2:5]]
        pairs=[int(r['max10'])+int(r['min10']) for r in group if r['max10'] and r['min10']]
        joint=sum(all(r[k] for k in FIELDS[2:5]) for r in group)
        row=dict(site=sid,month=month,season=season(month),vintage='2026-12-24',
                 mode='LABEL_UTC',days=n,max_n=a,min_n=b,t_n=len(pairs),p_n=p,
                 joint_n=joint,era_n=n,reason='|'.join(sorted({r['flags'] for r in group
                                                              if r['flags']!='OK'})) or 'OK',
                 station_T=sum(pairs)/(20*n) if len(pairs)==n else None,
                 station_P=sum(int(r['p10']) for r in group)/10 if p==n else None)
        for mode,key,scale in zip(MODES,FIELDS[6:],[20*n,240*n,20*n,20*n,10,10,10]):
            value=sum(int(r[key]) for r in group)/scale
            row['era_'+mode]=value
            x=row['station_'+mode[0]]
            row['delta_'+mode]=None if x is None else x-value
        months.append(row)
    return months


def metrics(rows,mode):
    dif=[r['delta_'+mode] for r in rows if r['delta_'+mode] is not None]
    n=len(dif)
    out=dict(n=n,expected=len(rows),coverage=n/len(rows) if rows else None)
    if n:
        out.update(bias=stats.mean(dif),mae=stats.mean(map(abs,dif)),
                   rmse=math.sqrt(stats.mean(x*x for x in dif)),median=stats.median(dif))
        if mode[0]=='P':
            s=math.fsum(r['station_P'] for r in rows if r['station_P'] is not None)
            e=math.fsum(r['era_'+mode] for r in rows if r['station_P'] is not None)
            out.update(station_sum=s,era_sum=e,difference=s-e,pct=100*(s-e)/e if e>0 else None)
    return out


def interval(groups):
    blocks={y:v for y,v in groups.items() if len(v)>=6}
    out=dict(years=list(blocks),excluded=[y for y in groups if y not in blocks])
    if len(blocks)>=5:
        rng=random.Random(263)
        pool=list(blocks.values())
        def mean(b):
            return math.fsum(map(math.fsum,b))/sum(map(len,b))
        sims=[mean(rng.choices(pool,k=len(pool))) for _ in range(2000)]
        q=stats.quantiles(sims,n=40,method='inclusive')
        out.update(n=sum(map(len,pool)),bias=mean(pool),ci=[q[0],q[-1]])
    return out


def report(rows, mode):
    result=metrics(rows,mode)
    valid=[r for r in rows if r['delta_'+mode] is not None]
    years={str(y):[r['delta_'+mode] for r in valid if r['month'][:4]==str(y)] for y in range(2015,2025)}
    result['blocks']=interval(years)
    gate=len(valid)>=60 and sum(bool(v) for v in years.values())>=5
    for s in SEASONS:
        subset=[r for r in valid if r['season']==s]
        gate=gate and len(subset)>=10 and len({r['month'][:4] for r in subset})>=5
    result['gate']='PASS' if gate else 'PARTIAL'
    for label,fn,keys in [('annual',lambda r:r['month'][:4],years),
                          ('seasonal',lambda r:r['season'],SEASONS),
                          ('calendar',lambda r:r['month'][-2:],[f'{k:02}' for k in range(1,13)])]:
        result[label]={k:metrics([r for r in rows if fn(r)==k],mode) for k in keys}
    for flag in (False,True):
        subset=[r['era_'+mode] for r in rows if (r['delta_'+mode] is not None)==flag]
        result['era_included' if flag else 'era_excluded']=stats.mean(subset) if subset else None
    result['joint_only']=metrics([r for r in rows if r['joint_n']==r['days']],mode)
    return result


def run(sid, meta, *args):
    if args:
        build(sid,meta,*args)
    rows=monthly(sid)
    write(sid+'_monthly.csv',[list(rows[0])]+[list(r.values()) for r in rows])
    out={mode:report(rows,mode) for mode in MODES}
    out['days']={k:sum(r[k] for r in rows) for k in ('max_n','min_n','t_n','p_n','joint_n')}
    out['months']={k:sum(r[k]==r['days'] for r in rows) for k in out['days']}
    Path(sid+'_results.json').write_bytes((json.dumps(out,indent=2,allow_nan=False)+'\n').encode())
    print(sid,out['days'],out['months'])
    for k in MODES:
        print(k,*(round(out[k][v],4) for v in ('n','bias','mae','rmse','median')),out[k]['gate'])


if __name__=='__main__':
    manifest=json.loads(Path('manifest.json').read_bytes())
    if len(sys.argv)>1:
        checked(Path(sys.argv[1])/'stations.txt',manifest['metadata'])
    for site,meta in manifest['sites'].items():
        run(site,meta,*sys.argv[1:])
