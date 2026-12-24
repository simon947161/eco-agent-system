"""Synthetic edge cases plus separate frozen-data checks."""
import csv
import json
import unittest
from fractions import Fraction as F

import study as s


def fixture():
    return dict(latitude=-37.,longitude=147.25,timezone='GMT',utc_offset_seconds=0,
                daily_units={'time':'iso8601',s.T:'°C',s.P:'mm'},
                daily={'time':[f'1980-02-{i:02}' for i in range(1,30)],
                       s.T:[11.1]*29,s.P:[.1]*29})


class Edges(unittest.TestCase):
    def test_inclusive(self):
        self.assertEqual(s.cut(list(range(36)),8),31.5)
        self.assertEqual(s.cut(list(range(36)),0),3.5)
        self.assertIsNone(s.cut(list(range(35)),0))

    def test_strict(self):
        for t,p in ((31.5,0),(32,3.5)):
            self.assertFalse(s.classify(t,p,31.5,3.5)[3])
        self.assertTrue(s.classify(32,3,31.5,3.5)[3])

    def test_structural(self):
        self.assertEqual(s.classify(5,0,4,0),('STRUCTURAL_ZERO',True,False,False))
        self.assertIsNone(s.classify(5,None,4,1)[3])

    def test_month_isolation(self):
        pairs = {(y,1):(y-1979,y-1979) for y in range(1979,2015)}
        pairs[2015,1] = (40,0)
        pairs[2015,2] = (40,0)
        days = dict.fromkeys(s.MONTHS,0)
        rows = s.evaluate('sample',pairs,days,{},'fixture')[-120:]
        self.assertTrue(rows[0]['joint'])
        self.assertEqual(rows[1]['reason'],'incomplete_reference')
        self.assertEqual(s.stats(rows)['eligible'],1)
        self.assertIsNone(s.interval(rows[:1]))

    def test_cartesian(self):
        flags = [s.classify(i,j,8,1)[3] for i in range(10) for j in range(10)]
        self.assertEqual(sum(flags)/len(flags),.01)
        self.assertEqual(sum(s.classify(i,9-i,8,1)[3] for i in range(10)),1)
        self.assertEqual(sum(s.classify(i,i,8,1)[3] for i in range(10)),0)

    def test_calendar(self):
        obj = fixture()
        self.assertEqual(s.aggregate(obj,'Dinner Plain')[0][1980,2],(F(111,10),F(29,10)))
        obj['daily'][s.P][1] = None
        self.assertFalse(s.aggregate(obj,'Dinner Plain')[0])
        for values in obj['daily'].values():
            values.pop(1)
        self.assertFalse(s.aggregate(obj,'Dinner Plain')[0])

    def test_invalid(self):
        for k,v in [('time','1980-02-02'),('time','1980-02-30'),('time','2025-01-01'),
                    (s.T,float('nan')),(s.P,float('inf')),(s.P,-.1)]:
            obj = fixture()
            obj['daily'][k][0] = v
            with self.assertRaises(ValueError):
                s.aggregate(obj,'Dinner Plain')

    def test_metadata(self):
        for field,value in [('timezone','AEST'),('utc_offset_seconds',3600),
                            ('daily_units',{'time':'iso8601',s.T:'K',s.P:'mm'}),
                            ('latitude',0)]:
            obj = fixture()
            obj[field] = value
            with self.assertRaises(ValueError):
                s.aggregate(obj,'Dinner Plain')

    def test_support(self):
        a,b = [dict(eligible=True,month=m) for m in ('a','b')]
        self.assertEqual(s.common([[a,b],[a,dict(b,eligible=False)]]),{'a'})
        self.assertEqual(s.longest([True,True,None,True,False,True]),2)
        self.assertIsNone(s.rate(0,0))

    def test_year_blocks(self):
        self.assertEqual(s.interval([dict(joint=True)]*120),[1,1])


class Replay(unittest.TestCase):
    def test_monitor_rows(self):
        report = json.loads((s.ROOT/'summary.json').read_text())
        with (s.ROOT/'monthly.csv').open(encoding='utf8') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),2208)
        self.assertEqual(len({(r['site'],r['month']) for r in rows}),2208)
        self.assertEqual(set(report),set(s.SITES))
        for site in s.SITES:
            test = [r for r in rows if r['site']==site and r['phase']=='test']
            self.assertEqual(len(test),120)
            valid = [r for r in test if r['eligible']=='True']
            out = report[site]['overall']
            self.assertEqual(len(valid),out['eligible'])
            self.assertEqual(sum(r['joint']=='True' for r in valid),out['joint'])
            for r in valid:
                self.assertEqual((r['base_n'],r['status']),('36','OK'))
                self.assertEqual(r['joint']=='True',float(r['T_C'])>float(r['T90'])
                                 and float(r['P_mm'])<float(r['P10']))
