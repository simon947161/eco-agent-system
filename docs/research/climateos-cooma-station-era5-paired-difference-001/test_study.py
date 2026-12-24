"""Synthetic fixtures only."""
import unittest
from pathlib import Path
import study as s


def example():
    return [['A','20160229',k,v,'','','a',''] for k,v in
            zip(s.VARS,['80','-10','0'])]


def leap(rows):
    return list(s.station(rows,'A'))[424]


class Tests(unittest.TestCase):
    def test_leap(self):
        self.assertEqual(leap(example())[:5],['A','2016-02-29',80,-10,0])
        with self.assertRaises(ValueError):
            next(s.station(example()*2,'A'))
        for index,x in [(0,'B'),(1,'20150229'),(3,'NaN')]:
            rows=example()
            rows[0][index]=x
            with self.assertRaises(ValueError):
                next(s.station(rows,'A'))

    def test_missing(self):
        for j,v in [(4,'T'),(4,'A'),(5,'R'),(6,'x'),(3,'-9999'),(3,'-1'),(2,'MDPR')]:
            rows=example()
            rows[-1][j]=v
            self.assertEqual(leap(rows)[2:5],[80,-10,None])
        self.assertEqual(leap(example()[1:])[2:5],[None,-10,0])
        rows=example()
        rows[0][3]='-11'
        self.assertEqual(leap(rows)[2:5],[None,None,0])

    def test_windows(self):
        # UTC T=48..71. 09 at +10 is index 47, +11 is 46.
        t=list(range(100))
        p=[0]*100
        for j,v in [(23,1),(24,2),(47,4),(48,8),(49,16),(72,32),(73,64)]:
            p[j]=v
        self.assertEqual(s.windows(t,p,48),[119,1428,93,91,48,6,3])
        self.assertEqual(s.windows(t,p,72)[4],64)

    def test_units(self):
        d=dict(latitude=0,longitude=0,elevation=1,utc_offset_seconds=0,timezone='GMT',
               hourly_units=dict(time='iso8601',temperature_2m='°C',precipitation='mm'))
        s.units(d,[0,0,1])
        for change in [dict(timezone='local'),dict(hourly_units={}),dict(elevation=0)]:
            with self.assertRaises(ValueError):
                s.units({**d,**change},[0,0,1])
        with self.assertRaises(ValueError):
            s.checked(Path('manifest.json'),dict(bytes=0,sha256=''))

    def test_metrics(self):
        rows=[dict(station_P=x,era_P_UTC=y,delta_P_UTC=None if x is None else x-y)
              for x,y in [(1,4),(6,2),(None,9)]]
        a=s.metrics(rows,'P_UTC')
        self.assertEqual([a[k] for k in ('n','bias','mae','median','difference')],[2,.5,3.5,.5,1])
        self.assertAlmostEqual(a['rmse'],12.5**.5)
        self.assertAlmostEqual(a['pct'],100/6)
        self.assertIsNone(s.metrics([dict(station_P=1,era_P_UTC=0,delta_P_UTC=1)],'P_UTC')['pct'])
        self.assertEqual(s.metrics([],'T_UTC')['n'],0)

    def test_blocks(self):
        groups={y:[1]*6 for y in range(5)}
        self.assertEqual(s.interval(groups)['ci'],[1,1])
        groups[0]=[2]*5
        self.assertNotIn('ci',s.interval(groups))
        self.assertEqual(s.season('2015-12'),'DJF')
        self.assertEqual(s.season('2016-03'),'MAM')

    def test_month_gate(self):
        from unittest.mock import patch
        from io import StringIO
        import csv
        f=StringIO()
        writer=csv.writer(f)
        writer.writerow(s.FIELDS)
        for i,d in enumerate(s.DATES):
            writer.writerow(['A',d,80 if i else '',-10,2 if i!=31 else '','fixture',70,84,70,70,2,2,2])
        f.seek(0)
        with patch('builtins.open',return_value=f):
            rows=s.monthly('A')
        self.assertIsNone(rows[0]['delta_T_UTC'])
        self.assertEqual(rows[0]['delta_P_UTC'],0)
        self.assertIsNone(rows[1]['delta_P_UTC'])
        self.assertEqual(rows[1]['delta_T_UTC'],0)
        self.assertEqual(s.report(rows,'T_UTC')['joint_only']['n'],118)
        self.assertEqual(s.report(rows[:4],'T_UTC')['gate'],'PARTIAL')


if __name__=='__main__':
    unittest.main(verbosity=2)
