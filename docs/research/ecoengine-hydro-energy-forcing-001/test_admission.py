"""Synthetic boundary fixtures and mutation tests of the real evidence."""
import copy
import json
import unittest
import admission as a
import check as c


class Tests(unittest.TestCase):
    def test_units(self):
        self.assertEqual(a.layer_mm(.2,.5),100)
        self.assertEqual(a.flow_mm(5,1000,True),5)
        for x,y in [(1.1,.5),(.1,0)]:
            with self.assertRaises(ValueError):
                a.layer_mm(x,y)
        for area,match in [(0,True),(100,False)]:
            with self.assertRaises(ValueError):
                a.flow_mm(3,area,match)
        self.assertAlmostEqual(a.layer_mm(.24,.1)-a.layer_mm(.2,.1),12-2-3-3)
        self.assertAlmostEqual(a.reduce_day('shortwave_radiation',[400]*24)[1],(150+170+60+20)*86400/1e6)

    def test_intervals(self):
        series=[100]+[20]*23+[50]
        self.assertAlmostEqual(a.hour_day('shortwave_radiation',series,0)[1],510*.0036)
        self.assertEqual(a.hour_day('precipitation',series,0),(24,510))
        self.assertAlmostEqual(a.hour_day('temperature_2m',series,0)[1],560/24)
        series[5]=None
        self.assertEqual(a.hour_day('shortwave_radiation',series,0),(23,None))
        with self.assertRaises(ValueError):
            a.hour_day('precipitation',series[:-1],0)

    def test_flags(self):
        obs=[['ASN00070217','20150101',k,v,'','','a',''] for k,v in
             [('TMAX','123'),('TMIN','34'),('PRCP','0')]]
        self.assertEqual(next(a.station(obs))['PRCP'],0)
        for i,v in [(2,'MDPR'),(3,'-1'),(3,'-9999'),(4,'T'),(5,'R'),(6,'A')]:
            x=copy.deepcopy(obs)
            x[2][i]=v
            self.assertIsNone(next(a.station(x))['PRCP'])
        with self.assertRaises(ValueError):
            next(a.station(obs*2))
        obs[0][3]='10'
        self.assertIsNone(next(a.station(obs))['midpoint'])
        for i,v in [(1,'20150229'),(0,'other')]:
            x=copy.deepcopy(obs)
            x[0][i]=v
            with self.assertRaises(ValueError):
                next(a.station(x))

    def test_bounds(self):
        for k,v in [('TMIN',float('nan')),('PRCP',-1),('relative_humidity_2m',101),
                    ('soil_moisture_0_to_7cm',1.1),('surface_pressure',0)]:
            self.assertFalse(a.valid(k,v))

    def test_reject(self):
        for changes in [(0,'station'),(1,'W/m²'),(2,'mean'),(3,'actual_ET'),
                        (3,'treatment'),(3,'closure'),(4,'local')]:
            args=['extra','mm','sum','demand','UTC']
            args[changes[0]]=changes[1]
            with self.assertRaises(ValueError):
                a.authorize('et0_fao_evapotranspiration',*args)

    def test_calendar(self):
        days=c.read('daily.csv')
        self.assertEqual(days[424]['date'],'2016-02-29')
        for bad in [days[:-1],days[:424]+[days[423]]+days[425:]]:
            with self.assertRaises(ValueError):
                a.parse(bad)

    def test_real(self):
        rows=c.read('monthly.csv')
        inv=c.read('inventory.csv')
        contract=json.load(c.open_json('contract.json'))
        c.validate(rows,inv,contract)
        for k,v in [('unit','K'),('clock','local'),('source','extra'),('use','causal')]:
            with self.assertRaises(ValueError):
                c.validate([{**rows[0],k:v}]+rows[1:],inv,contract)
        with self.assertRaises(ValueError):
            c.validate([rows[1]]+rows[1:],inv,contract)
        missing=next(r for r in rows if r['status']=='UNKNOWN')
        missing['value']='0'
        with self.assertRaises(ValueError):
            c.validate(rows,inv,contract)
        for k in contract['gates']:
            bad=copy.deepcopy(contract)
            bad['gates'][k]['status']='PASS'
            with self.assertRaises(ValueError):
                c.validate(rows,inv,bad)


if __name__=='__main__':
    unittest.main(verbosity=2)
