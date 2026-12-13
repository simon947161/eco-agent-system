import calendar,gzip,json,math
from pathlib import Path
p=Path('.')
START=1981;END=2024;LAST=(2024,3);REF=(1991,2020);LAGS=range(-6,7)

def quant(a,q):
 a=sorted(a);return a[max(0,min(len(a)-1,math.ceil(q*len(a))-1))]
def make_events(dates,vals,detrend=False):
 x=list(range(len(vals)))
 if detrend:
  xb=sum(x)/len(x);yb=sum(vals)/len(vals);s=sum((i-xb)*(v-yb) for i,v in zip(x,vals))/sum((i-xb)**2 for i in x);vals=[v-(yb+s*(i-xb)) for i,v in zip(x,vals)]
 thr={m:quant([v for d,v in zip(dates,vals) if int(d[5:7])==m and REF[0]<=int(d[:4])<=REF[1]],.2) for m in range(1,13)}
 return [int(v<=thr[int(d[5:7])]) for d,v in zip(dates,vals)]
def stat(a,b,ix):
 q=[(a[i],b[i]) for i in ix if a[i] is not None and b[i] is not None];n=len(q);na=sum(x==1 for x,y in q);nb=sum(y==1 for x,y in q);nj=sum(x==1 and y==1 for x,y in q);p0=nb/n if n else 0;p1=nj/na if na else 0
 return {'n':n,'A_dry':na,'B_dry':nb,'joint':nj,'rr':p1/p0 if p0 else None,'rd':p1-p0}
def metrics(a,b):
 rows=[]
 for lag in LAGS:
  idx=[i for i in range(len(a)) if 0<=i+lag<len(b)];z=stat(a,b,[i+lag for i in []] if False else [i for i in idx if 0<=i+lag<len(b)])
  # Correctly pair A[i] with B[i+lag] using aligned arrays.
  pairs=[(a[i],b[i+lag]) for i in range(len(a)) if 0<=i+lag<len(b) and a[i] is not None and b[i+lag] is not None]
  n=len(pairs);na=sum(x==1 for x,y in pairs);nb=sum(y==1 for x,y in pairs);joint=sum(x==1 and y==1 for x,y in pairs);p0=nb/n if n else 0;p1=joint/na if na else 0
  rows.append({'lag':lag,'n':n,'A_dry':na,'B_dry':nb,'joint':joint,'rr':p1/p0 if p0 else None,'rd':p1-p0})
 obs=max(abs(math.log(z['rr'])) for z in rows if z['rr'] and z['rr']>0);null=[];ny=len(a)//12
 for sy in range(1,ny):
  sh=12*sy;bb=b[-sh:]+b[:-sh];sts=[]
  for lag in LAGS:
   pairs=[(a[i],bb[i+lag]) for i in range(len(a)) if 0<=i+lag<len(bb)];n=len(pairs);na=sum(x==1 for x,y in pairs);nb=sum(y==1 for x,y in pairs);nj=sum(x==1 and y==1 for x,y in pairs);rr=(nj/na)/(nb/n) if n and na and nb else None
   if rr and rr>0:sts.append(abs(math.log(rr)))
  if sts:null.append(max(sts))
 return {'lag0':rows[6],'lag2':rows[8],'familywise_p':(1+sum(v>=obs for v in null))/(1+len(null)),'n_year_shifts':len(null),'all_lags':rows}

def gpcp(weight):
 series={k:{} for k in ['loess_plateau_box','southern_mdb_box']}
 for reg in series:
  arr=[]
  for f in sorted((p/'gpcp_raw').glob(f'gpcp_{reg}_*.csv')):
   coords=[line for line in f.name.split('_') if line.startswith(('p','m'))]
   # parse from filename tail: region_Lat_Lon
   q=f.stem.split('_');lat=float(q[-2][1:])*(1 if q[-2][0]=='p' else -1);lon=float(q[-1][1:])
   vals={}
   import csv
   for r in csv.DictReader(f.open(encoding='utf-8-sig',newline='')):
    d=r['time'][:7];v=float(r['precip[unit="mm/day"]']);y,m=map(int,d.split('-'));vals[d]=v*calendar.monthrange(y,m)[1]
   arr.append((lat,vals))
  dates=sorted(arr[0][1]);weights=[1.0 if weight=='equal' else math.cos(math.radians(lat)) for lat,_ in arr]
  for d in dates:series[reg][d]=sum(s[d]*w for (lat,s),w in zip(arr,weights))/sum(weights)
 return series

def nasa(weight):
 series={}
 for reg,name in [('loess_plateau_box','nasa_power_loess_plateau_box.json.gz'),('southern_mdb_box','nasa_power_southern_mdb_box.json.gz')]:
  data=json.loads(gzip.decompress((p/name).read_bytes()));buckets={}
  for f in data['features']:
   lon,lat=f['geometry']['coordinates'][:2];w=1.0 if weight=='equal' else math.cos(math.radians(lat))
   for d,v in f['properties']['parameter']['PRECTOTCORR'].items():
    if len(d)!=6 or not d.isdigit():continue
    y,m=int(d[:4]),int(d[4:]);key=f'{y:04d}-{m:02d}'
    if 1981<=y<=2024 and 1<=m<=12 and (y<2024 or m<=3) and v not in (None,-999):
     num,den=buckets.get(key,(0,0));buckets[key]=(num+float(v)*w,den+w)
  series[reg]={d:num/den*calendar.monthrange(*map(int,d.split('-')))[1] for d,(num,den) in buckets.items()}
 return series

def evaluate(product,weight,det=False):
 src=nasa(weight) if product=='NASA POWER/MERRA-2' else gpcp(weight);dates=sorted(set(src['loess_plateau_box'])&set(src['southern_mdb_box']))
 ev=[make_events(dates,[src[r][d] for d in dates],det) for r in ['loess_plateau_box','southern_mdb_box']]
 return {'product':product,'weighting':weight,'linear_detrend_before_threshold':det,'period':[dates[0],dates[-1]],'n_months':len(dates),**metrics(*ev)}

rows=[]
for prod in ['NASA POWER/MERRA-2','GPCP V2.3']:
 for weight in ['cosine','equal']:
  for det in [False,True]:rows.append(evaluate(prod,weight,det))
out={'method_note':'Same fixed boxes, 1991-2020 calendar-month p20, -6..+6 lags, max-|log(RR)| circular year shifts. Common period ends 2024-03. Equal vs cosine weighting and linear detrending are sensitivities, not alternate primary hypotheses.','results':rows}
(p/'cross_product_sensitivity.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
for x in rows:print(x['product'],x['weighting'],'detrend',x['linear_detrend_before_threshold'],'lag0',x['lag0']['rr'],'lag2',x['lag2']['rr'],'family_p',x['familywise_p'],'shifts',x['n_year_shifts'])

