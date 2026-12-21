"""Independent hand calculations plus scientifically meaningful refusal cases."""
import copy
import hashlib
import io
import json
import platform
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path
from models import advisory, balance, costs, energy, et0_penman

ROOT = Path(__file__).resolve().parent
INPUTS = json.loads((ROOT / 'inputs.json').read_text(encoding='utf-8'))
CASE = json.loads((ROOT / 'synthetic_case.json').read_text(encoding='utf-8'))


class ScientificTests(unittest.TestCase):
    def setUp(self):
        self.c = copy.deepcopy(CASE)

    def refuse(self):
        result = advisory(self.c)
        self.assertEqual('REFUSE', result['status'], result)
        self.assertIsNone(result['gross_mm'])
        self.assertFalse(result['actuator_enabled'])

    def test_hand_water_storage_and_stress(self):
        r = advisory(self.c)
        self.assertAlmostEqual(72, r['taw_mm'])
        self.assertAlmostEqual(40, r['initial_depletion_mm'])
        # independent arithmetic: Ks=(72-40)/(72-36); D'=40+4*(8/9)-2
        self.assertAlmostEqual(41 + 5/9, r['balance']['next_depletion'])
        self.assertAlmostEqual(24 + 17/18, r['gross_mm'])
        self.assertEqual('SYNTHETIC_REVIEW_ONLY', r['status'])

    def test_hand_penman_monteith(self):
        # Numerator .920448 + .6025167785, denominator .29972.
        self.assertAlmostEqual(1.5229647785234899 / .29972, et0_penman(.188, .0665, 12, 0, 25, 2, 1.5))

    def test_mass_balance_across_wet_and_dry_edges(self):
        for d in (0, 20, 72):
            for et in (0, 4, 15):
                for rain in (0, 5, 200):
                    r = balance(d, 72, et, rain, 0)
                    self.assertAlmostEqual(d + et - rain, r['next_depletion'] + r['unmet'] - r['drainage'])
                    self.assertTrue(0 <= r['next_depletion'] <= 72)

    def test_missing_moisture_is_not_zero(self):
        del self.c['layers'][0]['theta']; self.refuse()
    def test_null_is_not_zero(self):
        self.c['effective_rain_mm_day'] = None; self.refuse()
    def test_nan_refused(self):
        self.c['layers'][0]['theta'] = float('nan'); self.refuse()
    def test_percent_units_refused(self):
        self.c['units']['theta'] = '%'; self.refuse()
    def test_real_input_refused(self):
        self.c['synthetic'] = False; self.refuse()
    def test_single_point_is_not_profile(self):
        self.c['representation'] = 'POINT_10CM'; self.refuse()
    def test_calibration_required(self):
        self.c['calibration_id'] = None; self.refuse()
    def test_bad_qc_refused(self):
        self.c['qc'] = 'UNKNOWN'; self.refuse()
    def test_stale_refused(self):
        self.c['issue_at'] = '2026-12-11T00:00:00+00:00'; self.refuse()
    def test_future_availability_refused(self):
        self.c['available_at'] = '2026-12-10T00:00:00+00:00'; self.refuse()
    def test_timezone_required(self):
        self.c['observed_at'] = '2026-12-09T00:00:00'; self.refuse()
    def test_overlap_refused(self):
        self.c['layers'][1]['top_m'] = .1; self.refuse()
    def test_gap_refused(self):
        self.c['layers'][1]['top_m'] = .3; self.refuse()
    def test_root_support_refused(self):
        self.c['root_depth_m'] = .9; self.refuse()
    def test_retention_inversion_refused(self):
        self.c['layers'][0]['wilting_point'] = .4; self.refuse()
    def test_zero_efficiency_refused(self):
        self.c['irrigation_efficiency'] = 0; self.refuse()
    def test_negative_rain_refused(self):
        self.c['effective_rain_mm_day'] = -2; self.refuse()
    def test_freezing_or_salinity_refused(self):
        self.c['frozen_or_saline'] = True; self.refuse()
    def test_uncertainty_crosses_trigger(self):
        for layer in self.c['layers']: layer['uncertainty_theta'] = .03
        r = advisory(self.c)
        self.assertEqual('REVIEW_THRESHOLD_UNCERTAIN', r['status'])
        self.assertIsNone(r['gross_mm'])
    def test_gross_limit_refuses_instead_of_clipping(self):
        self.c['gross_cap_mm'] = 10
        self.assertEqual('REFUSE_GROSS_CAP', advisory(self.c)['status'])
    def test_wet_case_no_trigger(self):
        for layer in self.c['layers']: layer['theta'] = .29
        self.assertEqual('NO_SYNTHETIC_TRIGGER', advisory(self.c)['status'])
    def test_unknown_forcing_origin_refused(self):
        self.c['et0_source_kind'] = 'observed'; self.refuse()
    def test_large_daily_step_refused(self):
        self.c['root_depth_m'] = .05
        self.c['layers'] = [self.c['layers'][0]]
        self.c['layers'][0]['bottom_m'] = .05
        self.c['et0_mm_day'] = 15
        self.refuse()


class EconomicEnergyTests(unittest.TestCase):
    def test_bom_and_independent_landed_arithmetic(self):
        r = next(x for x in costs(INPUTS) if x['quantity'] == 1000 and x['retail_usd'] == 399 and x['channel'] == 'direct')
        # Explicit independently summed worksheet line totals, USD.
        b = 64 + 7 + 1.8 + 8 + 2 + 2.5 + 7 + 10 + 11 + 7 + 4 + 10 + 3
        self.assertAlmostEqual(b, r['bom_usd'])
        self.assertAlmostEqual(b / .97 * 1.05 + 7, r['landed_usd'])
        expected = 399 / 1.1 * .97 - (b / .97 * 1.05 + 7) * 1.05 - 26 - 50
        self.assertAlmostEqual(expected, r['contribution_after_nre_usd'])
    def test_fx_direction_and_roundtrip(self):
        r = costs(INPUTS)[0]
        self.assertAlmostEqual(r['landed_usd'], r['landed_aud'] * .6593)
        self.assertAlmostEqual(r['landed_aud'], r['landed_cny'] / 4.4006)
    def test_nre_does_not_vanish_for_one_unit(self):
        r = costs(INPUTS)[0]
        self.assertEqual(50000, r['nre_per_unit_usd'])
        self.assertLess(r['contribution_after_nre_usd'], -49000)
    def test_declining_yield_worsens_cost(self):
        changed = copy.deepcopy(INPUTS); changed['yield'][2] = .8
        self.assertGreater(costs(changed)[12]['landed_usd'], costs(INPUTS)[12]['landed_usd'])
    def test_zero_yield_refused(self):
        changed = copy.deepcopy(INPUTS); changed['yield'][0] = 0
        with self.assertRaises(ValueError): costs(changed)
    def test_cost_ceiling_is_30pct_after_nre(self):
        r = next(x for x in costs(INPUTS) if x['quantity'] == 1000 and x['retail_usd'] == 499 and x['channel'] == 'dealer')
        ceiling = r['bom_ceiling_for_30pct_after_nre_usd']
        variable = (ceiling / .97 * 1.05 + 7) * 1.05 + 26
        self.assertAlmostEqual(.3, (r['manufacturer_net_usd'] - variable - 50) / r['manufacturer_net_usd'])
    def test_sensor_duty_energy_handcheck(self):
        r = energy(INPUTS['energy'])
        self.assertAlmostEqual(4/15, r['probe_load_wh'])
        self.assertAlmostEqual(13.056, r['usable_battery_wh'])
        self.assertAlmostEqual(3.3, r['harvest'][2]['wh'])
    def test_no_sun_and_stuck_sensor_failure(self):
        r = energy(INPUTS['energy'])
        self.assertLess(r['harvest'][0]['surplus_wh'], 0)
        self.assertGreater(r['stuck_probe_daily_wh'], r['harvest'][-1]['wh'])
    def test_sampling_and_radio_retry_sensitivity(self):
        e = copy.deepcopy(INPUTS['energy']); e['samples_day'] *= 2; e['retry_multiplier'] = 10
        self.assertGreater(energy(e)['daily_wh'], energy(INPUTS['energy'])['daily_wh'])


if __name__ == '__main__':
    started = datetime.now(timezone.utc).isoformat()
    timer = time.perf_counter()
    stream = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromModule(__import__(__name__))
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    record = dict(started_utc=started, seconds=time.perf_counter()-timer, python=platform.python_version(),
                  tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
                  skipped=len(result.skipped), success=result.wasSuccessful(), output=stream.getvalue(),
                  code_sha256=hashlib.sha256((ROOT/'models.py').read_bytes()).hexdigest(),
                  limits='Synthetic local arithmetic only; no hardware, field accuracy, RF, solar, transport or certification tests.')
    (ROOT/'evidence').mkdir(exist_ok=True)
    (ROOT/'evidence'/'test_results.json').write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
    print(stream.getvalue())
    raise SystemExit(0 if result.wasSuccessful() else 1)
