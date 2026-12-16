import unittest
from unittest.mock import patch
from models import read,run,digest
W1,W2,W3=[read(k+'.json')['cases'] for k in ('W1','W2','W3')]

class Checks(unittest.TestCase):
    def test_W1_conservation(self):
        for case in W1.values():
            for key in ('BASE','SHIFT','FAILSAFE'):
                data=case[key]
                self.assertEqual(len(data['hourly']),24)
                self.assertEqual(sum(row['jobs'] for row in data['hourly']),80)
                for row in data['hourly']:
                    self.assertAlmostEqual(row['total_kW'],row['IT_kW']*1.2+8)
    def test_W1_closed_form(self):
        c=W1['reference']
        self.assertEqual(c['BASE']['kWh'],80*24+80*1.2)
        self.assertAlmostEqual(c['SHIFT']['kWh'],80*24+84*1.2)
        self.assertAlmostEqual(c['admitted_base_minus_shift']['kgCO2e'],96*.8-100.8*.3)
        self.assertAlmostEqual(c['admitted_base_minus_shift']['peak_kW'],128-105.2)
    def test_W1_negative_and_neutral(self):
        self.assertAlmostEqual(W1['dirty']['admitted_base_minus_shift']['kgCO2e'],-18.96)
        self.assertAlmostEqual(W1['neutral']['admitted_base_minus_shift']['kgCO2e'],0)
    def test_W1_fallback(self):
        for c in W1.values(): self.assertEqual(c['BASE']['hourly'],c['FAILSAFE']['hourly'])
        self.assertIsNone(W1['late']['SHIFT']['admitted_completion'])
        self.assertIsNone(W1['capacity']['admitted_base_minus_shift'])
    def test_W2_report(self):
        r={x['id']:x for x in read('evidence.json')['records']}
        self.assertEqual(r['jp-02']['saved_kWh']+sum(r['jp-season']['value']),r['jp-01']['saved_kWh'])
        self.assertAlmostEqual(r['jp-01']['saved_kWh']*100/r['jp-01']['value'],32162.60,places=2)
    def test_W2_balance(self):
        for c in W2.values():
            for key in ('BASE','CONTROL'):
                for r in c[key]['hourly']:
                    self.assertAlmostEqual((r['T_end_C']-r['T_start_C'])*5000,
                        (r['T_out_C']-r['T_start_C'])*r['effective_UA_W_K']+r['solar_W']+r['internal_W']+r['HVAC_W'])
    def test_W2_same_service(self):
        for key in ('BASE','CONTROL'):
            r=W2['reference'][key]
            self.assertEqual(r['vent_m3'],7200)
            self.assertEqual(r['discomfort_K_h'],0)
            self.assertAlmostEqual(r['hourly'][-1]['T_end_C'],23)
    def test_W2_no_credit(self):
        self.assertAlmostEqual(W2['flat']['saving_pct'],-10)
        self.assertIsNone(W2['undersized']['saving_pct'])
        self.assertIsNone(W2['leaky']['saving_pct'])
    def test_W3_energy(self):
        for case in W3.values():
            for r in case:
                self.assertAlmostEqual(r['facility_kWh'],1000*r['PUE'])
                self.assertAlmostEqual(r['evaporative_kWh_th']+r['non_evaporative_kWh_th'],1000*r['rejected_MWth'])
                self.assertAlmostEqual(r['kgCO2e'],r['facility_kWh']*r['EF_kgCO2e_kWh'])
    def test_W3_water(self):
        for case in W3.values():
            for r in case:
                self.assertAlmostEqual(r['withdrawal_m3'],r['consumption_m3']+r['discharge_m3'])
                self.assertAlmostEqual(r['evaporation_m3']*675,r['evaporative_kWh_th'])
                self.assertAlmostEqual(r['WUE_withdraw_L_kWh_IT'],r['withdrawal_m3'])
    def test_W3_tradeoff(self):
        dry,wet,hybrid=W3['SA_hot_reference']
        self.assertAlmostEqual(wet['withdrawal_m3'],1216*.8/675*4/3+.02)
        self.assertFalse(wet['water_cap_pass'])
        self.assertGreater(hybrid['consumption_m3'],0)
        self.assertGreater(dry['facility_kWh'],wet['facility_kWh'])
        self.assertGreater(W3['SA_hot_humid'][1]['facility_kWh'],wet['facility_kWh'])
        self.assertGreater(W3['SA_hot_low_cycles'][1]['withdrawal_m3'],wet['withdrawal_m3'])
    def test_missing(self):
        with patch('models.read',return_value={'missing':None}):
            with self.assertRaises(ValueError):run()
    def test_lineage(self):
        x=read('evidence.json')
        claim_ids={i['id'] for i in read('../claim_registry.json')+x['records']}
        source_ids={s['id'] for s in read('../SOURCE_INDEX.json')}|set(x['source_urls'])
        for k,v in x['model_links'].items():
            r=read(k+'.json')
            self.assertTrue(set(v['claim_ids'])<=claim_ids and set(v['source_ids'])<=source_ids)
            self.assertEqual(r['context_only'],v)
            for path,sha in r['sha256'].items():self.assertEqual(digest(path),sha)
if __name__=='__main__': unittest.main(verbosity=2)
