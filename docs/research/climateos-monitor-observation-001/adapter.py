"""Offline monthly research adapter v1. Git blobs only."""
import calendar, csv, hashlib, io, json, math, subprocess, sys
from pathlib import Path

PIN = '28f7bd44a88c36af3982595796ed4563728e17aa'
ROOT = 'docs/research/observation-validation/CLIMATEOS-OBSERVATION-VALIDATION-001/'
HASH = {
    'monthly.csv': 'cf7a7a840d2903a94a25fd766d707cfe5cd5ad4da604f101a0a80e00fefb36fb',
    'summary.json': '07cd4a46cc99c025badd8efaa42136ecb7d4b038827561cfe9e7425619c0e8bb',
    'manifest.json': 'b249a51e0dcb11169ca8e04d5ab28fefe55631ec05970b81ec4b5b07baaf6904'}
SITES = ['Dinner Plain','Batlow','Tumut','Wagga Wagga']
CELLS = [[-37,147.25],[-35.5,148.15],[-35.3,148.25],[-35.1,147.35]]
FIELDS = 'site month vintage season phase valid_days base_n T_C P_mm T90 P10 T_delta_C P_delta_mm status reason eligible hot dry_literal joint_literal joint excess_C deficit_mm SILO_mm SILO_n SILO_P10 SILO_status SILO_dry_literal'.split()
NUM = 'T_C P_mm T90 P10 SILO_mm SILO_P10'.split()
FLAGS = 'eligible hot dry_literal joint_literal joint SILO_dry_literal'.split()


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def checked(name, data):
    need(digest(data) == HASH[name], name + ' SHA256 mismatch')
    return data.decode()


def inputs(repo='.'):
    return {n: checked(n, subprocess.check_output(
        ['git','-C',repo,'cat-file','blob', PIN+':'+ROOT+n])) for n in HASH}


def classify(t,p,a,b,test):
    if None in (t,p,a,b):
        return 'MISSING', None, None, None, None
    need(all(map(math.isfinite,(t,p,a,b))) and min(p,b)>=0, 'invalid measurement')
    hot, dry = t>a, p<b
    return ('OK' if b else 'STRUCTURAL_ZERO', hot, dry, hot and dry,
            hot and dry if test and b else None)


def adapt(raw):
    for name in HASH:
        checked(name, raw[name].encode())
    manifest = json.loads(raw['manifest.json'])
    summary = json.loads(raw['summary.json'])
    rows = list(csv.DictReader(io.StringIO(raw['monthly.csv'])))
    validate(rows, manifest)
    return dict(version=1, pin=PIN, hashes=HASH, sources=manifest, sites=SITES,
                cells=CELLS, rows=rows, stats=[dict(summary[s]['overall'],
                interval=summary[s]['year_interval']) for s in SITES])


def validate(rows, manifest):
    # Bind all source metadata including rights, cells, timestamps and raw hashes.
    need(digest((json.dumps(manifest,indent=2)+'\n').encode()) == HASH['manifest.json'],
         'source receipt mismatch')
    need(len(rows)==2208, 'coverage')
    for i,r in enumerate(rows):
        site,m = divmod(i,552)
        y,k = 1979+m//12, m%12+1
        test = y>=2015
        need(list(r)==FIELDS and r['site']==SITES[site] and
             r['month']==f'{y}-{k:02}' and r['vintage']==f'era{site+1}.json'
             and r['phase']==('test' if test else 'reference'), f'key/schema {i}')
        need(r['valid_days']==str(calendar.monthrange(y,k)[1]) and
             r['base_n']==r['SILO_n']=='36' and not r['reason'], 'support')
        for key in NUM:
            r[key] = float(r[key]) if r[key] else None
        t,p,a,b,s,c = [r[key] for key in NUM]
        status,h,d,j,_ = classify(t,p,a,b,test)
        other,_,sd,_,_ = classify(0,s,0,c,test)
        need(status==r['status']=='OK' and other==r['SILO_status']=='OK','availability')
        for key,v in zip(FLAGS,[test,h,d,j,j,sd]):
            need(r[key]==str(v), key+' mismatch')
            r[key]=v


def build(repo='.'):
    data=json.dumps(adapt(inputs(repo)),separators=(',',':'),allow_nan=False)
    template=Path('view.html.in').read_text(encoding='utf8')
    return template.replace('@HASH@',digest(data.encode())).replace('@DATA@',data).encode()


if __name__=='__main__':
    html=build(*sys.argv[1:])
    Path('index.html').write_bytes(html)
    print('index.html',digest(html))
