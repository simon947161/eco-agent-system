#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python -V
head -1 /usr/share/zoneinfo/tzdata.zi
python -m unittest -v
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
python solar.py 45.8 126.5 2026-12-31T23:14Z 2027-01-01T04:00Z --day 2027-01-01 --zone Asia/Shanghai > "$tmp"
python - "$tmp" <<'PY'
import json, sys, math
def compare(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:
            compare(a[k],b[k])
    elif isinstance(a,list):
        for x,y in zip(a,b,strict=True):
            compare(x,y)
    elif isinstance(a,float):
        assert math.isclose(a,b,abs_tol=1e-8,rel_tol=1e-12)
    else:
        assert a==b
compare(json.load(open(sys.argv[1])),json.load(open("example.json")))
print("CLI example PASS")
PY
