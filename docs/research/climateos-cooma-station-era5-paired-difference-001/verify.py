"""Independent arithmetic, no study imports. Optional two directories for raw checks."""
import csv
import gzip
import json
import random
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from fractions import Fraction as F
from hashlib import sha256
from math import isclose, sqrt
from pathlib import Path


def same(a,b):
    assert isclose(float(a),float(b),abs_tol=1e-10,rel_tol=1e-12),(a,b)


def raw_check(sid,records,meta,src,grid):
    st=Path(src)/(sid+'.csv.gz')
    data=Path(grid)/meta['grid_file']
    for f,key in [(st,'station'),(data,'era')]:
        assert sha256(f.read_bytes()).hexdigest()==meta[key]['sha256']
    obs={}
    for row in gzip.decompress(st.read_bytes()).decode().splitlines():
        site,dt,k,v,m,q,s,c=row.split(',')
        assert site==sid
        if '20150101'<=dt<='20241231' and k in ('TMAX','TMIN','PRCP'):
            assert not c
            if not (m or q) and s=='a' and v!='-9999' and (k!='PRCP' or int(v)>=0):
                assert (dt,k) not in obs
                obs[dt,k]=int(v)
    h=json.loads(data.read_bytes(),parse_float=F)['hourly']
    t,p={},{}
    for stamp,x,y in zip(h['time'],h['temperature_2m'],h['precipitation'],strict=True):
        d=datetime.fromisoformat(stamp)
        assert d not in t and (10*x)%1==(10*y)%1==0
        t[d]=int(x*10)
        p[d-timedelta(hours=1)]=int(y*10)  # interval start
    for row in records:
        label=row['date'].replace('-','')
        a,b,r=[obs.get((label,k)) for k in ('TMAX','TMIN','PRCP')]
        if None not in (a,b) and a<b:
            a=b=None
        assert [a,b,r]==[int(row[k]) if row[k] else None for k in ('max10','min10','p10')]
        d=datetime.fromisoformat(row['date'])
        for k,start,finish in [('utc',0,0),('10',-1,-25),('11',-2,-26)]:
            highs=[t[d+timedelta(hours=start+j)] for j in range(24)]
            lows=[t[d+timedelta(hours=finish+j)] for j in range(24)]
            rain=sum(p[d+timedelta(hours=finish+j)] for j in range(24))
            tk,pk=('utc20','utcP10') if k=='utc' else ('t'+k+'_20','p'+k+'_10')
            assert max(highs)+min(lows)==int(row[tk]) and rain==int(row[pk])
            if k=='utc':
                assert sum(highs)==int(row['sum24_10'])


def check(sid,meta):
    daily=list(csv.DictReader(open(sid+'_daily.csv')))
    months=list(csv.DictReader(open(sid+'_monthly.csv')))
    results=json.load(open(sid+'_results.json'))
    assert len(daily)==3653 and len(months)==120
    if len(sys.argv)>1:
        raw_check(sid,daily,meta,*sys.argv[1:])
    groups=defaultdict(list)
    for i,d in enumerate(daily):
        assert d['date']==(datetime(2015,1,1)+timedelta(days=i)).date().isoformat()
        groups[d['date'][:7]].append(d)
    by_mode=defaultdict(dict)
    for (label,g),row in zip(groups.items(),months,strict=True):
        assert row['month']==label and row['site']==sid and len(g)==int(row['days'])
        assert row['season']==('DJF DJF MAM MAM MAM JJA JJA JJA SON SON SON DJF'.split()[int(label[-2:])-1])
        hi=[r['max10'] for r in g]
        lo=[r['min10'] for r in g]
        pr=[r['p10'] for r in g]
        for k,values in [('max_n',hi),('min_n',lo),('p_n',pr),('t_n',[x and y for x,y in zip(hi,lo)]),
                          ('joint_n',[x and y and z for x,y,z in zip(hi,lo,pr)])]:
            assert sum(map(bool,values))==int(row[k])
        for key,col,factor in [('T_UTC','utc20',20),('T_MEAN','sum24_10',240),
                               ('T_10','t10_20',20),('T_11','t11_20',20),
                               ('P_UTC','utcP10',10),('P_10','p10_10',10),('P_11','p11_10',10)]:
            is_t=key.startswith('T')
            e=sum(F(r[col]) for r in g)/factor/(len(g) if is_t else 1)
            same(e,row['era_'+key])
            target=hi+lo if is_t else pr
            if all(target):
                x=sum(map(F,target))/(20*len(g) if is_t else 10)
                same(x,row['station_'+key[0]])
                same(x-e,row['delta_'+key])
                by_mode[key][label]=x-e
            else:
                assert not row['delta_'+key] and not row['station_'+key[0]]
    for key,mapping in by_mode.items():
        result=results[key]
        def compare(d,r):
            n=len(d)
            assert n==r['n']
            if n:
                same(sum(d)/n,r['bias'])
                same(sum(map(abs,d))/n,r['mae'])
                same(sqrt(sum(x*x for x in d)/n),r['rmse'])
                same((sorted(d)[(n-1)//2]+sorted(d)[n//2])/2,r['median'])
                if key.startswith('P'):
                    same(sum(d),r['difference'])
        compare(list(mapping.values()),result)
        for group,field in [('annual',lambda r:r['month'][:4]),('seasonal',lambda r:r['season']),
                            ('calendar',lambda r:r['month'][-2:])]:
            for tag,sub in result[group].items():
                compare([mapping[r['month']] for r in months if field(r)==tag and r['month'] in mapping],sub)
        year=[]
        for y in range(2015,2025):
            v=[d for k,d in mapping.items() if k.startswith(str(y))]
            if len(v)>=6:
                year.append((float(sum(v)),len(v)))
        if len(year)>=5:
            rng=random.Random(263)
            dist=[]
            for _ in range(2000):
                a,b=zip(*(year[int(rng.random()*len(year))] for _ in year))
                dist.append(sum(a)/sum(b))
            dist.sort()
            for p,value in zip([.025,.975],result['blocks']['ci']):
                i=1999*p
                same(dist[int(i)]+(i%1)*(dist[int(i)+1]-dist[int(i)]),value)
        else:
            assert 'ci' not in result['blocks']
    print(sid,'PASS 3653 days, 120 months, 7 modes, grouped metrics and block endpoints',
          'including raw' if len(sys.argv)>1 else 'derived only')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    for site,rec in json.load(open('manifest.json'))['sites'].items():
        check(site,rec)
