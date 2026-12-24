"""Recover the complete rationale for a recorded case and compare its saved actions."""
import argparse
import csv
import gzip
import json
from pathlib import Path
from kernel import evaluate


def inspect(index, root=Path('results')):
    with gzip.open(root/'actions.csv.gz','rt') as f:
        saved=[v for v in csv.DictReader(f) if v['case']==str(index)]
    if len(saved)!=10:
        raise ValueError('Expected 10 rows for case 0..6143')
    c={k:type(v)(saved[0][k]) for k,v in json.loads(Path('dev.json').read_text()).items()}
    result=evaluate(c,True)
    for a,b in zip(result['rows'],saved):
        for key,v in a.items():
            if isinstance(v,str):
                assert v==b[key],key
            elif isinstance(v,(float,int)):
                assert abs(v-float(b[key]))<1e-9,key
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('index',type=int)
    args=parser.parse_args()
    print(json.dumps(inspect(args.index),indent=2,allow_nan=False))
