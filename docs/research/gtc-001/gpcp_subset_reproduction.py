"""Small NOAA PSL GPCP V2.3 fixed-box comparison, standard library only.
By default retrieves twelve point time series; --offline uses retained CSV files.
"""
import argparse,csv,hashlib,json,math,random,time,urllib.parse,urllib.request
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).parent
START='1981-01';END='2024-03';REF=(1991,2020);LAGS=range(-6,7);B=2000;SEED=232002
REGIONS={'loess_plateau_box':[(lat,lon) for lat in (36.25,38.75) for lon in (106.25,108.75,111.25)],'southern_mdb_box':[(lat,lon) for lat in (-36.25,-33.75) for lon in (141.25,143.75,146.25)]}
BASE='https://psl.noaa.gov/thredds/ncss/grid/Datasets/gpcp/precip.mon.mean.nc'
def fetch(region,lat,lon):
 name=f'gpcp_{region}_{lat:+.2f}_{lon:.2f}.csv'.replace('+','p').replace('-','m')
 p=ROOT/'gpcp_raw'/name;p.parent.mkdir(exist_ok=True)
 params={'var':'precip','latitude':str(lat),'longitude':str(lon),'time_start':'1981-01-01T00:00:00Z','time_end':'2024-03-01T00:00:00Z','timeStride':'1','accept':'csv'}
 url=BASE+'?'+urllib.parse.urlencode(params)
 req=urllib.request.Request(url,headers={'User-Agent':'ClimateOS-Baseline-001/1.0'})
 with urllib.request.urlopen(req,timeout=60) as r: data=r.read();status=r.status
 p.write_bytes(data)
 return name,url,status,data

def read_series(path):
 rows=list(csv.DictReader(path.open(encoding='utf-8-sig',newline='')))
 out={}
 for r in rows:
  d=r['time'][:7];v=float(r['precip[unit="mm/day"]'])
  if not math.isfinite(v) or v < 0: continue
  y,m=map(int,d.split('-'));days=__import__('calendar').monthrange(y,m)[1]
  out[d]=v*days
 if len(out)!=519: raise ValueError(f'{path.name}: expected 519 values, got {len(out)}')
 return out

def percentile(v,q):
 a=sorted(v);return a[max(0,min(len(a)-1,math.ceil(q*len(a))-1))]
def events(series):
 dates=sorted(series);th={}
 for m in range(1,13):
  th[m]=percentile([v for d,v in series.items() if int(d[5:7])==m and REF[0]<=int(d[:4])<=REF[1]],.2)
 return dates,[int(series[d]<=th[int(d[5:7])]) for d in dates],th
def stat(a,b,idx):
 pairs=[(a[i],b[i]) for i in idx if a[i] is not None and b[i] is not None];n=len(pairs);na=sum(x==1 for x,y in pairs);nb=sum(y==1 for x,y in pairs);joint=sum(x==1 and y==1 for x,y in pairs)
 p0=nb/n if n else 0;p1=joint/na if na else 0
 return {'n':n,'n_A':na,'n_B':nb,'joint':joint,'pB':p0,'pB_given_A':p1,'rr':p1/p0 if p0 else None,'rd':p1-p0}
def lag_stat(a,b,lag):
 n=len(a);idx=[i for i in range(n) if 0<=i+lag<n];return stat(a,[*b],[(i) for i in idx if i+lag <len(b)]) if lag==0 else stat(a,b,[(i) for i in range(n) if 0<=i+lag<n])
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--offline',action='store_true');args=ap.parse_args();t=time.perf_counter();source={};man=[]
 for region,pts in REGIONS.items():
  cellseries=[]
  for lat,lon in pts:
   name=f'gpcp_{region}_{lat:+.2f}_{lon:.2f}.csv'.replace('+','p').replace('-','m');p=ROOT/'gpcp_raw'/name
   if not args.offline:
    name,url,status,data=fetch(region,lat,lon);p=ROOT/'gpcp_raw'/name
   else:
    data=p.read_bytes();url=None;status='RETAINED_OFFLINE'
   cellseries.append(read_series(p))
   man.append({'file':'gpcp_raw/'+name,'lat':lat,'lon':lon,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'url':url,'http_status':status})
  dates=sorted(cellseries[0]);series={d:sum(cellseries[k][d]*math.cos(math.radians(pts[k][0])) for k in range(len(pts)))/sum(math.cos(math.radians(x[0])) for x in pts) for d in dates}
  source[region]=series
 a_dates,a,ta=events(source['loess_plateau_box']);b_dates,b,tb=events(source['southern_mdb_box']);assert a_dates==b_dates and a_dates[0]==START and a_dates[-1]==END
 lags=[]
 for lag in LAGS:
  pairs=[(a[i],b[i+lag]) for i in range(len(a)) if 0<=i+lag<len(b)];n=len(pairs);na=sum(x==1 for x,y in pairs);nb=sum(y==1 for x,y in pairs);joint=sum(x==1 and y==1 for x,y in pairs);p0=nb/n if n else 0;p1=joint/na if na else 0
  s={'n':n,'n_source_events':na,'n_target_events':nb,'n_joint':joint,'p_target_baseline':p0,'p_target_given_source':p1,'rr':p1/p0 if p0 else None,'risk_difference':p1-p0,'lag_months_b_after_a':lag};lags.append(s)
 obs=max(abs(math.log(x['rr'])) for x in lags if x['rr'] and x['rr']>0);null=[]
 for sy in range(1,(len(a)//12)):
  sh=12*sy;bb=b[-sh:]+b[:-sh];stats=[]
  for lag in LAGS:
   pairs=[(a[i],bb[i+lag]) for i in range(len(a)) if 0<=i+lag<len(bb)];n=len(pairs);na=sum(x==1 for x,y in pairs);nb=sum(y==1 for x,y in pairs);joint=sum(x==1 and y==1 for x,y in pairs);rr=(joint/na)/(nb/n) if n and na and nb else None
   if rr and rr>0:stats.append(abs(math.log(rr)))
  if stats:null.append(max(stats))
 p_fwer=(1+sum(x>=obs for x in null))/(1+len(null))
 # Paired year-cluster bootstrap intervals for predeclared lag 0 and +2 (descriptive, not family-adjusted).
 rng=random.Random(SEED)
 for row in lags:
  if row['lag_months_b_after_a'] not in (0,2): continue
  lag=row['lag_months_b_after_a'];years=sorted({int(d[:4]) for d in a_dates});groups={y:[] for y in years}
  for i,d in enumerate(a_dates):
   j=i+lag
   if 0<=j<len(b_dates):groups[int(d[:4])].append((a[i],b[j]))
  rrs=[];rds=[]
  for _ in range(B):
   sample=[pair for y in [rng.choice(years) for _ in years] for pair in groups[y]]
   n=len(sample);na=sum(x==1 for x,y in sample);nb=sum(y==1 for x,y in sample);joint=sum(x==1 and y==1 for x,y in sample)
   if n and na and nb:
    p0=nb/n;p1=joint/na;rrs.append(p1/p0);rds.append(p1-p0)
  def pct(v,q):v=sorted(v);return v[min(len(v)-1,max(0,math.ceil(q*len(v))-1))]
  row['rr_ci95_year_block_bootstrap_unadjusted']=[round(pct(rrs,.025),6),round(pct(rrs,.975),6)]
  row['rd_ci95_year_block_bootstrap_unadjusted']=[round(pct(rds,.025),6),round(pct(rds,.975),6)]
 # For equal-cell weighting sensitivity compare grid-cell unweighted regional mean with same monthly thresholds and same lags.
 output={'dataset':'NOAA PSL GPCP V2.3 monthly satellite-gauge precipitation','period':[START,END],'n_months':len(a_dates),'reference':['1991-01','2020-12'],'region_cell_count':{k:len(v) for k,v in REGIONS.items()},'source_units':'mm/day; converted each monthly mean rate to calendar-month accumulation mm','regional_weights':'cos(latitude) point-cell area approximation; six 2.5-degree cells per box','dry_event':'local calendar-month 1991-2020 p20 threshold','lag_months':[-6,6],'year_shift_null':{'shifts':len(null),'familywise_p':p_fwer},'lag_results':lags,'thresholds_mm_month':{'A':ta,'B':tb},'response_manifest':man,'runtime_s':round(time.perf_counter()-t,3),'limitations':['GPCP is satellite-gauge merged product and distinct from NASA POWER/MERRA-2 but shares some gauge/satellite inputs; not fully statistically independent.','Boxes are proxies, not authoritative boundaries.','The record ends 2024-03 to align with archived GPCP V2.3; cannot validate recent event dates.','P20 single dry-month event; not drought or disaster.','No ENSO/IOD/SAM conditioning; fixed 13-lag family null has only 42 year shifts.']}
 (ROOT/'gpcp_reproduction_results.json').write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({'period':output['period'],'n_months':len(a_dates),'lag0':lags[6],'lag2':lags[8],'p_fwer':p_fwer,'n_shifts':len(null),'runtime_s':output['runtime_s'],'files':len(man)},indent=2))
if __name__=='__main__':main()
