import copy
import json
import unittest
from pathlib import Path
from economics import full_system, crossover, retail_bundle, point_reference, calibration_counts, wilson_lower
from fixture_adapter import adapt
from fixtures import fixture

NOW='2026-12-09T20:05:00Z'
CFG=json.loads((Path(__file__).parent/'inputs.json').read_text(encoding='utf-8'))


class CostTests(unittest.TestCase):
    def test_manual_landed_purchase(self):
        a=full_system(CFG,'A1',1,1000)
        self.assertAlmostEqual(a['sensor_landed'],2*146*1.05+12)
        self.assertAlmostEqual(a['gateway_landed_allocated'],99*1.05+10)

    def test_manual_custom_yield(self):
        b=full_system(CFG,'B',10,1000)
        self.assertAlmostEqual(b['sensor_landed'],203.3/0.97*1.05+7)

    def test_shared_gateway_does_not_reduce_zone_installation(self):
        a=full_system(CFG,'A1',1,1000); b=full_system(CFG,'A1',10,1000)
        self.assertEqual(a['commissioning'],b['commissioning'])
        self.assertAlmostEqual(a['gateway_landed_allocated'],10*b['gateway_landed_allocated'])
        self.assertGreater(a['fully_allocated_3y_ex_gst'],b['fully_allocated_3y_ex_gst'])

    def test_no_false_ecowitt_equivalence(self):
        self.assertFalse(full_system(CFG,'A2',10,1000)['measurement_equivalent_candidate'])

    def test_nre_amortization(self):
        a=full_system(CFG,'B',10,100); b=full_system(CFG,'B',10,1000)
        self.assertAlmostEqual(a['fully_allocated_3y_ex_gst']-b['fully_allocated_3y_ex_gst'],792)

    def test_no_crossover_when_variable_not_cheaper(self):
        self.assertIsNone(crossover(20000,70000,100,100))
        self.assertIsNone(crossover(20000,70000,100,101))
        self.assertEqual(crossover(20000,70000,300,200),500)

    def test_crossover_both_sides(self):
        a=full_system(CFG,'A1',10,1000); b=full_system(CFG,'B',10,1000)
        n=crossover(a['fixed_nre'],b['fixed_nre'],a['variable_3y_ex_recoverable_gst'],b['variable_3y_ex_recoverable_gst'])
        def delta(q):
            return (b['variable_3y_ex_recoverable_gst']+b['fixed_nre']/q)-(a['variable_3y_ex_recoverable_gst']+a['fixed_nre']/q)
        self.assertLessEqual(delta(n),0); self.assertGreater(delta(n-1),0)

    def test_retail_fee_and_gst_not_double_counted(self):
        a=full_system(CFG,'A1',10,1000); r=retail_bundle(CFG,a,399,'direct')
        self.assertAlmostEqual(r['net_receipts'],399/1.1*0.97)
        self.assertAlmostEqual(r['contribution'],r['net_receipts']-a['fully_allocated_3y_ex_gst'])
        self.assertAlmostEqual(retail_bundle(CFG,a,r['break_even_including_gst'],'direct')['contribution'],0)

    def test_high_replacement_and_low_yield_worsen_cost(self):
        b=full_system(CFG,'B',10,1000)
        c=copy.deepcopy(CFG); c['custom_scenarios']['target_cost_unquoted']['yield']=0.90
        self.assertGreater(full_system(c,'B',10,1000)['fully_allocated_3y_ex_gst'],b['fully_allocated_3y_ex_gst'])
        self.assertGreater(full_system(CFG,'B',10,1000,overrides={'replacement_probability_per_point_3y':0.5})['fully_allocated_3y_ex_gst'],b['fully_allocated_3y_ex_gst'])

    def test_reject_invalid_numeric_inputs(self):
        for y in [0,1.01,float('nan'),True]:
            with self.subTest(y=y):
                c=copy.deepcopy(CFG); c['custom_scenarios']['target_cost_unquoted']['yield']=y
                with self.assertRaises(ValueError): full_system(c,'B',1,1000)
        for q in [0,True,1.5]:
            with self.assertRaises(ValueError): full_system(CFG,'A1',1,q)
        with self.assertRaises(ValueError): full_system(CFG,'A1',0,1000)
        with self.assertRaises(ValueError): full_system(CFG,'A1',1,1000,overrides={'replacement_probability_per_point_3y':1.1})


class CalibrationTests(unittest.TestCase):
    def test_gravimetric_identity(self):
        r=point_reference(150,130,100,1)
        self.assertAlmostEqual(r['theta'],0.2)
        self.assertAlmostEqual(r['theta'],r['gravimetric']*r['bulk_density_g_cm3'])

    def test_bad_reference_rejected(self):
        for args in [(100,110,100),(100,90,0),(300,100,100),(True,1,1)]:
            with self.assertRaises(ValueError): point_reference(*args)

    def test_no_pseudoreplicated_count(self):
        c=calibration_counts(CFG['calibration_plan'])
        self.assertEqual(c['independent_holdout_packs'],36)
        self.assertEqual(c['visits_per_family'],864)
        self.assertLess(c['nominal_holdout_effective_n'],432)
        self.assertLess(c['trend_33_of_36_wilson_lower'],0.8)
        self.assertGreater(c['trend_34_of_36_wilson_lower'],0.8)

    def test_trend_small_sample_cannot_pass_optimistically(self):
        self.assertLess(wilson_lower(6,6),0.8)
        with self.assertRaises(ValueError): wilson_lower(1,0)


class AdapterTests(unittest.TestCase):
    def test_units_and_default_off(self):
        r=adapt(fixture(),NOW)
        self.assertEqual(r['status'],'MAPPED_FIXTURE_ONLY')
        self.assertEqual([x['value_or_null'] for x in r['records']],[0.25,20,100])
        self.assertEqual([x['unit'] for x in r['records']],['m3/m3','degC','mS/m'])
        self.assertEqual(r['admission'],'QUARANTINE')
        self.assertFalse(r['writer_enabled']); self.assertFalse(r['advisory_enabled'])

    def test_ecowitt_remains_relative(self):
        r=adapt(fixture('ecowitt_wh51l'),NOW)
        self.assertEqual(r['records'][0]['unit'],'relative_percent')
        self.assertEqual(r['records'][0]['representation'],'point_relative_index')

    def test_custom_same_supported_physical_variables(self):
        self.assertEqual(adapt(fixture('custom_sen0604'),NOW)['status'],'MAPPED_FIXTURE_ONLY')

    def test_null_not_zero(self):
        f=fixture(); f['values']['vwc'].update(value=None,qc='missing',missing_reason='fixture-probe-timeout')
        r=adapt(f,NOW); self.assertIsNone(r['records'][0]['value_or_null'])
        f['values']['vwc']['missing_reason']=None
        self.assertEqual(adapt(f,NOW)['status'],'REFUSE')

    def test_replay_is_idempotent_without_retimestamping(self):
        f=fixture(); r=adapt(f,NOW)
        self.assertEqual(adapt(f,NOW,[r['record_key']])['status'],'DUPLICATE')
        self.assertEqual(r['records'][0]['observed_at_utc'],f['meta']['observed_at_utc'])

    def test_live_schema_unknown_family_refused(self):
        for key,value in [('fixture',False),('schema','production'),('family','unknown')]:
            f=fixture(); f[key]=value
            self.assertEqual(adapt(f,NOW)['status'],'REFUSE')

    def test_stale_future_and_naive_timestamps_refused(self):
        for value in ['2026-12-01T20:00:00Z','2026-12-10T20:00:00Z','2026-12-09T20:00:00','2026-12-10T07:00:00+11:00']:
            f=fixture(); f['meta']['observed_at_utc']=value
            self.assertEqual(adapt(f,NOW)['status'],'REFUSE')

    def test_calibration_support_consent_and_privacy_refused(self):
        cases=[('calibration_valid_to','2025-01-01T00:00:00Z'),('calibration_status','validated'),
               ('support_kind','root_zone'),('consent_version',''),('latitude',-33),('api_key','fixture-not-secret'),('clock_uncertainty_seconds',100)]
        for key,value in cases:
            with self.subTest(key=key):
                f=fixture(); f['meta'][key]=value
                self.assertEqual(adapt(f,NOW)['status'],'REFUSE')

    def test_missing_metadata_and_measurement_refused(self):
        f=fixture(); del f['meta']['sensor_serial']
        self.assertEqual(adapt(f,NOW)['status'],'REFUSE')
        f=fixture(); del f['values']['bulk_ec']
        self.assertEqual(adapt(f,NOW)['status'],'REFUSE')

    def test_nan_boolean_bad_units_and_qc_refused(self):
        for key,value in [('value',float('nan')),('value',True),('value',101),('unit','m3/m3'),('qc','PASS_FIELD')]:
            with self.subTest(key=key,value=value):
                f=fixture(); f['values']['vwc'][key]=value
                self.assertEqual(adapt(f,NOW)['status'],'REFUSE')

    def test_input_unchanged_and_hash_stable(self):
        f=fixture(); saved=copy.deepcopy(f)
        self.assertEqual(adapt(f,NOW)['raw_sha256'],adapt(f,NOW)['raw_sha256'])
        self.assertEqual(f,saved)

    def test_malformed_inputs_fail_closed(self):
        for f in [None,{},[],{'schema':'box001.decoded-fixture.v1','fixture':True,'family':'sensecap_s2105','meta':None}]:
            self.assertEqual(adapt(f,NOW)['status'],'REFUSE')


if __name__=='__main__': unittest.main()
