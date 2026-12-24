"""Offline only. Adapt #251 compound.py (38fbbe3a663771fa95ffd60d37c03ddff4a22043).
Inclusive deciles and strict paired flags extended with exact fractions and QC.
"""
import calendar
import csv
import gzip
import hashlib
import json
import math
import random
from collections import defaultdict
from datetime import date
from fractions import Fraction as F
from pathlib import Path
from statistics import median, quantiles

ROOT = Path(__file__).resolve().parent
SITES = {'Dinner Plain': (-37.023, 147.241), 'Batlow': (-35.5199, 148.1472),
         'Tumut': (-35.3002, 148.2251), 'Wagga Wagga': (-35.1082, 147.3598)}
MONTHS = [(y, m) for y in range(1979, 2025) for m in range(1, 13)]
TEST = MONTHS[-120:]
T, P = 'temperature_2m_mean', 'precipitation_sum'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def number(x):
    require(type(x) in (int, float) and math.isfinite(x), "invalid number")
    return F(str(x))


def aggregate(d, site):
    lat, lon = SITES[site]
    require(abs(d['latitude']-lat) <= .126 and abs(d['longitude']-lon) <= .126, 'cell')
    require(d['daily_units'] == {'time': 'iso8601', T: '°C', P: 'mm'}
            and d['utc_offset_seconds'] == 0 and d['timezone'] == 'GMT', 'units/time')
    seen, groups = set(), defaultdict(list)
    x = d['daily']
    for label, t, p in zip(x['time'], x[T], x[P], strict=True):
        day = date.fromisoformat(label)
        require(label == day.isoformat() and 1979 <= day.year <= 2024
                and day not in seen, 'date')
        seen.add(day)
        if p is not None:
            require(number(p) >= 0, 'negative precipitation')
        if t is not None:
            number(t)
        if t is not None and p is not None:
            groups[day.year, day.month].append((number(t), number(p)))
    paired = {}
    for k, pairs in groups.items():
        if len(pairs) == calendar.monthrange(*k)[1]:
            t, p = zip(*pairs)
            paired[k] = (sum(t)/len(t), sum(p))
    return paired, {k: len(groups[k]) for k in MONTHS}


def rain_archive(blocks):
    data = {s: {} for s in SITES}
    seen = set()
    for b in blocks:
        if b['variable'] != 'monthly_rain':
            continue
        n = b['native']
        require(b['sites'] == list(SITES) and n['units'] == 'mm' and
                n['scale_factor'] == .1 and n['add_offset'] == 3276.5, 'SILO schema')
        for s, (lat, lon) in SITES.items():
            y, x = b['centres'][s]
            require(abs(y-lat) <= .026 and abs(x-lon) <= .026, 'SILO cell')
        for label, row in zip(b['dates'], b['packed'], strict=True):
            day = date.fromisoformat(label + '-01')
            k = day.year, day.month
            require(day.year == b['year'] and k not in seen, 'SILO date')
            seen.add(k)
            for s, v in zip(SITES, row, strict=True):
                if v == n['_FillValue']:
                    continue
                require(type(v) is int and n['valid_min'] <= v <= n['valid_max'], 'packed')
                if 1979 <= day.year <= 2024:
                    data[s][k] = F(v+32765, 10)
    require(len(seen) == 1655 and set(MONTHS) <= seen, 'archive coverage')
    return data


def cut(base, index):
    return quantiles(base, n=10, method='inclusive')[index] if len(base) == 36 else None


def classify(t, p, high, low):
    if None in (t, p, high, low):
        return 'MISSING', None, None, None
    hot, dry = t > high, p < low
    return ('STRUCTURAL_ZERO' if low == 0 else 'OK'), hot, dry, hot and dry


def evaluate(site, pairs, days, rain, vintage):
    rows = []
    for y, m in MONTHS:
        ref = [pairs[z,m] for z in range(1979, 2015) if (z,m) in pairs]
        ts = [x[0] for x in ref]
        ps = [x[1] for x in ref]
        ss = [rain[z,m] for z in range(1979, 2015) if (z,m) in rain]
        high, low, sl = cut(ts, 8), cut(ps, 0), cut(ss, 0)
        t, p = pairs.get((y,m), (None,None))
        sp = rain.get((y,m))
        status, h, d, j = classify(t,p,high,low)
        sc, _, sd, _ = classify(0,sp,0,sl)
        test = y >= 2015
        rows.append(dict(site=site, month=f'{y}-{m:02}', vintage=vintage,
                         season=('DJF','MAM','JJA','SON')[(m%12)//3],
                         phase='test' if test else 'reference', valid_days=days[y,m],
                         base_n=len(ref), T_C=t, P_mm=p, T90=high, P10=low,
                         T_delta_C=t-median(ts) if t is not None and high is not None else None,
                         P_delta_mm=p-median(ps) if p is not None and low is not None else None,
                         status=status, reason=('incomplete_month' if p is None else
                         'incomplete_reference' if high is None else
                         'NOT_ASSESSABLE' if low == 0 else ''),
                         eligible=test and status=='OK', hot=h, dry_literal=d,
                         joint_literal=j, joint=j if status=='OK' else None,
                         excess_C=t-high if j else None, deficit_mm=low-p if j else None,
                         SILO_mm=sp, SILO_n=len(ss), SILO_P10=sl, SILO_status=sc,
                         SILO_dry_literal=sd))
    return rows


def rate(a,b):
    return a/b if b else None


def longest(flags):
    run = best = 0
    for flag in flags:
        run = run+1 if flag else 0
        best = max(run,best)
    return best


def interval(valid):
    if len(valid) != 120:
        return None
    counts = [sum(r['joint'] for r in valid[i:i+12]) for i in range(0,120,12)]
    rng = random.Random(258)
    sims = [sum(rng.choices(counts,k=10))/120 for _ in range(2000)]
    q = quantiles(sims,n=40,method='inclusive')
    return [q[0],q[-1]]


def stats(rows):
    ok = [r for r in rows if r['eligible']]
    n = len(ok)
    h,d,j = [sum(r[k] for r in ok) for k in ('hot','dry_literal','joint')]
    silo = [r for r in rows if r['SILO_status']=='OK']
    both = [r for r in ok if r['SILO_status']=='OK']
    rain = [r for r in rows if r['P_mm'] is not None]
    return dict(total=len(rows), eligible=n, missing=sum(r['status']=='MISSING' for r in rows),
                structural=sum(r['status']=='STRUCTURAL_ZERO' for r in rows),
                zero_rate=rate(sum(r['P_mm']==0 for r in rain),len(rain)),
                hot=h,dry=d,joint=j,hot_rate=rate(h,n),dry_rate=rate(d,n),
                joint_rate=rate(j,n),dry_given_hot=rate(j,h),product=rate(h*d,n*n),
                SILO_valid=len(silo),SILO_dry=sum(r['SILO_dry_literal'] for r in silo),
                overlap=len(both),disagree=sum(r['dry_literal']!=r['SILO_dry_literal'] for r in both))


def common(groups):
    return set.intersection(*({r['month'] for r in group if r['eligible']} for group in groups))


def main():
    manifest = json.loads((ROOT/'manifest.json').read_text())
    def load(name):
        entry = manifest[name]
        stored = (ROOT/'inputs'/entry['stored']).read_bytes()
        raw = stored if name.startswith('silo') else gzip.decompress(stored)
        require(hashlib.sha256(raw).hexdigest()==entry['sha256'], 'hash mismatch')
        return json.loads(gzip.decompress(stored))
    load('silo-seasonal.json.gz')  # verify inventory only
    rain = rain_archive(load('silo-history.json.gz')+load('silo.json.gz'))
    all_rows, groups, report = [], {}, {}
    for i,s in enumerate(SITES,1):
        name = f'era{i}.json'
        obj = load(name)
        pairs, days = aggregate(obj,s)
        rows = evaluate(s,pairs,days,rain[s],name)
        all_rows.extend(rows)
        groups[s] = rows[-120:]
    shared = common(groups.values())
    for site,rows in groups.items():
        report[site] = dict(overall=stats(rows), common=stats([r for r in rows if r['month'] in shared]),
                            longest_run=longest(r['joint'] for r in rows),
                            year_interval=interval([r for r in rows if r['eligible']]),
                            season={k:stats([r for r in rows if r['season']==k]) for k in ('DJF','MAM','JJA','SON')},
                            month={m:stats([r for r in rows if int(r['month'][-2:])==m]) for m in range(1,13)})
    with (ROOT/'monthly.csv').open('w',newline='',encoding='utf8') as out:
        w = csv.DictWriter(out,fieldnames=list(all_rows[0]),lineterminator='\n')
        w.writeheader()
        for r in all_rows:
            w.writerow({k:float(v) if isinstance(v,F) else v for k,v in r.items()})
    (ROOT/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__ == '__main__':
    main()
