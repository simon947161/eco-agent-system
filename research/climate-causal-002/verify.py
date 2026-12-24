"""Read-only offline comparison. Accept a baseline-only replay or full replay."""
from pathlib import Path
import hashlib
import json
import math
import sys


def compare(a,b):
    if isinstance(a,dict):
        if a.keys()!=b.keys():
            raise ValueError('keys differ')
        for k in a:
            if k not in ('seconds','pfn_seconds'):
                compare(a[k],b[k])
    elif isinstance(a,list):
        for x,y in zip(a,b,strict=True):
            compare(x,y)
    elif isinstance(a,float):
        if not math.isclose(a,b,abs_tol=1e-9,rel_tol=1e-9):
            raise ValueError((a,b))
    elif a!=b:
        raise ValueError((a,b))


if __name__=='__main__':
    if len(sys.argv)==1:
        for line in Path('SHA256SUMS').read_text().splitlines():
            expected,name = line.split()
            data = Path(name).read_bytes().replace(b'\r\n',b'\n')
            compare(expected,hashlib.sha256(data).hexdigest())
        print('manifest OK (LF)')
    else:
        def read(name):
            return [json.loads(x) for x in Path(name).read_text().splitlines()]
        ref,actual = read('results.jsonl'),read(sys.argv[1])
        if len(actual)!=18:
            raise ValueError('incomplete replay')
        baseline = all(r['pfn']=='NOT_RUN' for r in actual)
        if baseline:
            for r in ref:
                r['pfn']='NOT_RUN'
        compare(ref,actual)
        print('18 cases match excluding timing','baseline only' if baseline else 'including PFN')
