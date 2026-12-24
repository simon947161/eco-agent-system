import json
import csv
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest
from workbench import simulate
from apc import cases
from test_kernel import DEV


class Delivery(unittest.TestCase):
    def test_grid(self):
        grid=list(cases(json.loads(Path('benchmark.json').read_text())))
        self.assertEqual(len(grid),6144)
        self.assertEqual(len({tuple(c.values()) for c in grid}),6144)
        self.assertNotIn(DEV['seed'],{c['seed'] for c in grid})

    def test_ui_validation(self):
        for v in (-1,10,float('nan')):
            with self.assertRaises(ValueError):
                simulate({'case':dict(DEV,noise=v)})
        with self.assertRaises(ValueError):
            simulate({'case':DEV,'override':3})

    def test_ui_replan(self):
        rows=[simulate({'case':dict(DEV,seed=7),'override':b})['rows'][5] for b in (0,1)]
        self.assertEqual([r['first'] for r in rows],['sample','sample'])
        self.assertEqual([r['second'] for r in rows],['wait','reverse'])

    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'dev'
            subprocess.check_output([sys.executable,'-B','apc.py','case','--out',str(out)])
            d=json.loads((out/'case.json').read_text())
            self.assertEqual(d,simulate({'case':DEV}))
            with (out/'case.csv').open() as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),10)
            for v,r in zip(rows,d['rows']):
                self.assertEqual(v['method'],r['method'])
                self.assertEqual(float(v['loss']),r['loss'])
