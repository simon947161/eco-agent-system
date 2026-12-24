"""Separate arithmetic check on this complete snapshot. Optional #251 replay."""
import csv
import gzip
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

root = Path(__file__).resolve().parent


def check(test, label):
    if not test:
        raise ValueError(label)


def pair_mean(values, i):
    ordered = sorted(values)
    check(len(ordered)==36, "reference")
    return (ordered[i]+ordered[i+1])/2


if __name__ == "__main__":
    if len(sys.argv)>1:
        source = Path(sys.argv[1]).resolve()
        digest = hashlib.sha256(source.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
        check(digest == 'c84583c1af0c2b8143fc51940756ffe36fc44991b2da873c1a4174e17436ec7e', 'expected pinned compound.py')
        sys.path.insert(0,str(source.parent))
        import compound
        check(Path(compound.__file__).resolve()==source, "wrong import")
    with (root/'monthly.csv').open(encoding='utf8') as f:
        rows = list(csv.DictReader(f))
    for i, site in enumerate(('Dinner Plain','Batlow','Tumut','Wagga Wagga'),1):
        daily = json.loads(gzip.decompress((root/'inputs'/f'era{i}.json.gz').read_bytes()))['daily']
        t, p = defaultdict(list), defaultdict(list)
        for day, temp, rain in zip(daily['time'],daily['temperature_2m_mean'],
                                   daily['precipitation_sum'],strict=True):
            t[day[:7]].append(temp)
            p[day[:7]].append(rain)
        pairs, flags = {}, {}
        for row in rows:
            if row['site']!=site:
                continue
            k = row['month']
            y,m = map(int,k.split('-'))
            tv,pv = math.fsum(t[k])/len(t[k]), math.fsum(p[k])
            check(math.isclose(tv,float(row['T_C']),abs_tol=1e-10)
                  and math.isclose(pv,float(row['P_mm'])),k)
            pairs[y,m] = tv,pv
            if y>=2015:
                flags[y,m] = row['joint_literal']=='True'
        for (y,m),flag in flags.items():
            high = pair_mean([pairs[z,m][0] for z in range(1979,2015)],31)
            low = pair_mean([pairs[z,m][1] for z in range(1979,2015)],3)
            tv,pv = pairs[y,m]
            check(flag==(tv>high and pv<low),(site,y,m))
        check(len(pairs)==552 and len(flags)==120,site)
        if len(sys.argv)>1:
            check(flags==compound.detect(pairs,pairs,'own'),site)
        print(site,len(pairs),len(flags),sum(flags.values()))
