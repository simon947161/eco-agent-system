"""#275 v1. Offline only. Python 3.11+. No field model."""
import csv
import gzip
import hashlib
import json
import math
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

PIN='d6e90a77ac806c8a65aec78cc20f43d36570fc8bbfa6bd46d1e70296dfdcf745'
DAYS=[(date(2015,1,1)+timedelta(days=i)).isoformat() for i in range(3653)]
# source, native unit, aggregation, support, bound, intended use
FIELDS={
 'TMAX':('station','°C','mean','screen height unverified','temp','forcing'),
 'TMIN':('station','°C','mean','screen height unverified','temp','forcing'),
 'midpoint':('station','°C','mean','extrema proxy','temp','forcing'),
 'PRCP':('station','mm','sum','gauge height unverified','positive','forcing'),
 'temperature_2m':('grid','°C','mean','2 m','temp','forcing'),
 'precipitation':('grid','mm','sum','surface incl snow','positive','forcing'),
 'relative_humidity_2m':('extra','%','mean','2 m','rh','forcing'),
 'dew_point_2m':('extra','°C','mean','2 m','temp','forcing'),
 'wind_speed_10m':('extra','m/s','mean','10 m','positive','forcing'),
 'surface_pressure':('extra','hPa','mean','grid surface','pressure','forcing'),
 'shortwave_radiation':('extra','W/m²','integral','horizontal surface','positive','forcing'),
 'et0_fao_evapotranspiration':('extra','mm','sum','FAO grass reference','positive','demand'),
 'snowfall':('extra','cm','sum','fresh depth increment','positive','context'),
 'soil_moisture_0_to_7cm':('extra','m³/m³','mean','0–7 cm','theta','state'),
 'soil_moisture_7_to_28cm':('extra','m³/m³','mean','7–28 cm','theta','state'),
 'soil_moisture_28_to_100cm':('extra','m³/m³','mean','28–100 cm','theta','state')}
GROUPS={'station':[k for k,v in FIELDS.items() if v[0]=='station'],
        'atmosphere':[k for k,v in FIELDS.items() if v[0]!='station' and v[-1]!='state'],
        'state':[k for k,v in FIELDS.items() if v[-1]=='state'],'all':list(FIELDS)}


def need(ok,why):
    if not ok:
        raise ValueError(why)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def manifest():
    b=Path('manifest.json').read_bytes().replace(b'\r\n',b'\n')
    need(digest(b)==PIN,'frozen source manifest')
    return json.loads(b)


def read_raw(path,receipt):
    b=path.read_bytes()
    need(len(b)==receipt['bytes'] and digest(b)==receipt['sha256'],'input hash '+path.name)
    return b


def valid(k,x):
    if type(x) not in (int,float) or not math.isfinite(x):
        return False
    return {'temp':x>-273.15,'rh':0<=x<=100,'positive':x>=0,
            'pressure':x>0,'theta':0<=x<=1}[FIELDS[k][4]]


def authorize(k,source,unit,method,use,alignment):
    src,u,op,_,_,purpose=FIELDS[k]
    need((source,unit,method,use,alignment)==(src,u,op,purpose,
         'station_label' if src=='station' else 'UTC'),'contract mismatch')


def layer_mm(theta,thickness_m):
    need(0<=theta<=1 and math.isfinite(thickness_m) and thickness_m>0,'depth')
    return theta*thickness_m*1000


def flow_mm(volume_m3,area_m2,match):
    need(match is True and math.isfinite(area_m2) and area_m2>0 and
         math.isfinite(volume_m3) and volume_m3>=0,'area')
    return 1000*volume_m3/area_m2


def reduce_day(k,xs):
    n=sum(valid(k,x) for x in xs)
    if n!=len(xs):
        return n,None
    total=math.fsum(xs)
    op=FIELDS[k][2]
    return n,{'mean':total/n,'sum':total,'integral':total*3600/1e6}[op]


def hour_day(k,series,i):
    start=i+int(FIELDS[k][2]!='mean')
    part=series[start:start+24]
    need(len(part)==24,'hour gap')
    return reduce_day(k,part)


def station(rows):
    data={}
    for sid,stamp,k,v,m,q,s,clock in rows:
        need(sid=='ASN00070217','wrong station')
        if k not in ('TMAX','TMIN','PRCP'):
            continue
        d=datetime.strptime(stamp,'%Y%m%d')
        need(d.strftime('%Y%m%d')==stamp,'date')
        if not 2015<=d.year<=2024:
            continue
        key=(d.date().isoformat(),k)
        need(key not in data,'duplicate')
        x=int(v)
        data[key]=x/10 if s=='a' and not m and not q and x!=-9999 and valid(k,x/10) else None
    for day in DAYS:
        hi,lo,p=[data.get((day,k)) for k in ('TMAX','TMIN','PRCP')]
        if None not in (hi,lo) and lo>hi:
            hi=lo=None
        mid=None if None in (hi,lo) else (hi+lo)/2
        yield dict(zip(GROUPS['station'],[hi,lo,mid,p]))


def load_grid(b,source):
    obj=json.loads(b)
    need([obj[k] for k in ('latitude','longitude','elevation')]==[-36.25,149,936] and
         obj['timezone']=='GMT' and obj['utc_offset_seconds']==0,'grid/UTC')
    h=obj['hourly']
    n=87696 if source=='extra' else 87744
    origin=datetime(2015,1,1) if source=='extra' else datetime(2014,12,30)
    need(len(h['time'])==n and obj['hourly_units']['time']=='iso8601','time')
    for i,stamp in enumerate(h['time']):
        need(stamp==(origin+timedelta(hours=i)).isoformat(timespec='minutes'),'calendar')
    for k,(src,u,op,_,_,use) in FIELDS.items():
        if src==source:
            authorize(k,src,obj['hourly_units'][k],op,use,'UTC')
            need(len(h[k])==n,'hour count')
    return h


def rebuild(root,m):
    r=m['sources']
    read_raw(root/'local263/stations.txt',r['stations'])
    b=read_raw(root/'local263/ASN00070217.csv.gz',r['station'])
    st=station(csv.reader(gzip.decompress(b).decode('ascii').splitlines()))
    grid={key:load_grid(read_raw(root/path,r[key]),key) for key,path in
          [('grid','raw269/217.json'),('extra','raw275/era.json')]}
    rows=[]
    for i,obs in enumerate(st):
        row={'date':DAYS[i]}
        for k,(src,*_) in FIELDS.items():
            count,value=(reduce_day(k,[obs[k]]) if src=='station' else
                         hour_day(k,grid[src][k],24*i+(48 if src=='grid' else 0)))
            row[k]=value
            row[k+'_n']=count
        rows.append(row)
    save('daily.csv',rows)


def save(name,rows):
    with open(name,'w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def unit(k):
    return 'MJ/m²' if FIELDS[k][2]=='integral' else FIELDS[k][1]


def parse(rows):
    need([r['date'] for r in rows]==DAYS,'date sequence')
    grouped=defaultdict(list)
    for row in rows:
        need(list(row)==['date']+[x for k in FIELDS for x in (k,k+'_n')],'schema')
        for k,(src,*_) in FIELDS.items():
            n=int(row[k+'_n'])
            expected=1 if src=='station' else 24
            x=float(row[k]) if row[k]!='' else None
            need(0<=n<=expected and ((n==expected and valid(k,x)) or
                 (n<expected and x is None)),'quality '+k)
            row[k],row[k+'_n']=x,n
        hi,lo,mid=[row[k] for k in ('TMAX','TMIN','midpoint')]
        need((None in (hi,lo) and mid is None) or
             (None not in (hi,lo,mid) and hi>=lo and math.isclose((hi+lo)/2,mid)),'pair')
        grouped[row['date'][:7]].append(row)
    return grouped


def summarize(grouped):
    output=[]
    counts=defaultdict(int)
    for month,days in grouped.items():
        end=(date.fromisoformat(days[-1]['date'])+timedelta(days=1)).isoformat()
        ok=set()
        for k,(src,u,op,height,bound,use) in FIELDS.items():
            sta=src=='station'
            align='station_label' if sta else 'UTC'
            authorize(k,src,u,op,use,align)
            n=sum(d[k+'_n'] for d in days)
            expected=len(days)*(1 if sta else 24)
            value=None
            if n==expected:
                ok.add(k)
                value=math.fsum(d[k] for d in days)/(len(days) if op=='mean' else 1)
            output.append(dict(version=1,start=days[0]['date'],end_exclusive=end,
                clock=align,source=src,variable=k,unit=unit(k),operator=op,
                valid=n,expected=expected,status='VALID' if k in ok else 'UNKNOWN',
                value=value,use=use))
            counts[k]+=int(k in ok)
        for name,keys in GROUPS.items():
            counts[name]+=int(set(keys)<=ok)
    return output,counts


def main():
    m=manifest()
    if len(sys.argv)>1:
        rebuild(Path(sys.argv[1]),m)
    with open('daily.csv',encoding='utf8',newline='') as f:
        grouped=parse(list(csv.DictReader(f)))
    out,counts=summarize(grouped)
    save('monthly.csv',out)
    coverage=[]
    for k in FIELDS:
        subset=[r for r in out if r['variable']==k]
        coverage.append(dict(variable=k,source=FIELDS[k][0],valid=sum(r['valid'] for r in subset),
                        expected=sum(r['expected'] for r in subset),months=counts[k],
                        missing=' '.join(r['start'][:7] for r in subset if r['status']=='UNKNOWN')))
    save('coverage.csv',coverage)
    Path('support.json').write_bytes((json.dumps(dict(counts),sort_keys=True,indent=2)+'\n').encode())
    print(dict(counts))


if __name__=='__main__':
    main()
