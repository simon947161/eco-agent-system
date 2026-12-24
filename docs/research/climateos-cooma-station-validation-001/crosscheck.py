"""Independent calendar/set reconstruction and optimistic presence upper bound."""
import gzip
import json
import sys
from datetime import date, timedelta
from pathlib import Path

report = json.loads(Path('coverage.json').read_text())
for station, result in report.items():
    fields = ['TMIN','TMAX','PRCP']
    dates = {k:set() for k in fields}
    clean = {k:{} for k in fields}
    with gzip.open(Path(sys.argv[1])/(station+'.csv.gz'),'rt') as stream:
        for line in stream:
            sid, stamp, var, x, m, q, source, _ = line.rstrip('\n').split(',')
            if var not in fields or not '1979' <= stamp < '2025':
                continue
            assert sid == station
            d = date.fromisoformat(stamp[:4]+'-'+stamp[4:6]+'-'+stamp[6:])
            dates[var].add(d)
            if (m,q,source)==('','','a') and x!='-9999':
                clean[var][d] = int(x)
    present = set.intersection(*dates.values())
    good = {d for d in present if all(d in clean[k] for k in fields)
            and clean['TMIN'][d]<=clean['TMAX'][d] and clean['PRCP'][d]>=0}
    assert len(good)==result['paired_days']
    counts = [[0]*12 for _ in range(3)]
    day = date(1979,1,1)
    while day.year < 2025:
        k = day.month-1
        base = day.year<2015
        required = set()
        while day.month == k+1:
            required.add(day)
            day += timedelta(days=1)
        counts[0 if base else 1][k] += required <= good
        if base:
            counts[2][k] += required <= present
    assert counts[:2]==[result['base_n'],result['test_n']]
    assert max(counts[2])<36
    print(station,'PASS',len(good),counts)
