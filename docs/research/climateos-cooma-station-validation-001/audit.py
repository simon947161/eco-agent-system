"""#263 offline coverage audit. No climate outcomes before admission."""
import calendar
import csv
import gzip
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ELEMENTS = ('TMAX', 'TMIN', 'PRCP')
HASHES = {
    'ASN00070217': '2a31004459a8f398f8c4a75f32647db1aa7f604272e7fe8857bf81eac2a2de3b',
    'ASN00070278': '52ebc383a241bab6198639613f1fb966403a361535c22f244b1d2a04d95e4d0f',
}


def read(rows, station):
    seen, accepted, rejected = set(), {}, Counter()
    for sid, label, elem, value, m, q, source, time in rows:
        if sid != station:
            raise ValueError('mixed station')
        day = datetime.strptime(label, '%Y%m%d').date()
        if day.strftime('%Y%m%d') != label:
            raise ValueError('date')
        if not 1979 <= day.year <= 2024 or elem not in ELEMENTS:
            continue  # including separate accumulated totals
        key = (label, elem)
        if key in seen:
            raise ValueError('duplicate')
        seen.add(key)
        v = int(value)  # tenths of C or mm, never floats or NaN
        if source != 'a' or m or q or v == -9999 or (elem == 'PRCP' and v < 0):
            rejected[elem + ':' + (q or m or 'invalid')] += 1
            continue
        accepted.setdefault(label, {})[elem] = v
    valid = Counter()
    for label, values in accepted.items():
        if len(values) == 3:
            if values['TMAX'] < values['TMIN']:
                rejected['inversion'] += 1
            else:
                valid[label[:6]] += 1
    return valid, rejected


def coverage(valid):
    months = []
    for y in range(1979, 2025):
        for m in range(1, 13):
            key = f'{y}{m:02}'
            n = calendar.monthrange(y, m)[1]
            months.append(dict(month=key, paired_days=valid[key], required=n,
                               complete=valid[key] == n))
    base = [sum(r['complete'] for r in months[i:432:12]) for i in range(12)]
    test = [sum(r['complete'] for r in months[432+i::12]) for i in range(12)]
    return dict(paired_days=sum(valid.values()), base_n=base, test_n=test,
                full_reference_months=base.count(36), complete_reference=sum(base),
                complete_test=sum(test), possible_tests=sum(t for b,t in zip(base,test) if b==36)), months


def classify(t, p, high, low, test):
    """Synthetic policy tests only. Tuple status, literal joint, eligible joint."""
    if None in (t, p, high, low):
        return 'MISSING', None, None
    if low == 0:
        return 'STRUCTURAL_ZERO', False, None
    literal = t > high and p < low
    return 'OK', literal, literal if test else None


def common(left, right):
    return sorted(k for k in left.keys() & right.keys()
                  if left[k] is not None and right[k] is not None)


def rate(count, n):
    return count/n if n else None


def main(root):
    output = {}
    with open('coverage.csv','w',encoding='ascii',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['station','month','paired_days','required','complete','base_n','reason'])
        for sid, expected in HASHES.items():
            path = Path(root)/(sid+'.csv.gz')
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                raise ValueError('snapshot mismatch')
            with gzip.open(path,'rt',encoding='ascii',newline='') as stream:
                valid, rejected = read(csv.reader(stream), sid)
            result, months = coverage(valid)
            result['rejected'] = dict(rejected)
            output[sid] = result
            for i, row in enumerate(months):
                n = result['base_n'][i%12]
                reason = 'INCOMPLETE' if not row['complete'] else (
                    'REFERENCE' if i<432 else 'UNSUPPORTED' if n<36 else 'CHECK_ADMISSION')
                writer.writerow([sid,*row.values(),n,reason])
    Path('coverage.json').write_bytes((json.dumps(output,indent=2,sort_keys=True)+'\n').encode())
    print(output)


if __name__ == '__main__':
    main(sys.argv[1])
