"""Run with --p0-dir fixed checkout; standard library, offline, no upstream writes."""
import argparse
import copy
import hashlib
import importlib.util
import io
import json
import math
import platform
import sys
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode=True
from economics import full_system, crossover, retail_bundle, calibration_counts, point_reference
from fixture_adapter import adapt
from fixtures import fixture

ROOT=Path(__file__).resolve().parent


def write(name,value):
    (ROOT/'evidence').mkdir(exist_ok=True)
    (ROOT/'evidence'/name).write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def verified_p0(path):
    pins=json.loads((ROOT/'upstream_pins.json').read_text(encoding='utf-8'))
    checks=[]
    for name,pin in pins['files'].items():
        raw=(path/name).read_bytes()
        sha256=hashlib.sha256(raw).hexdigest()
        blob=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
        if sha256!=pin['sha256'] or blob!=pin['git_blob']:
            raise ValueError('UPSTREAM_CHANGED:'+name)
        checks.append(dict(file=name,sha256=sha256,git_blob=blob,matched=True))
    spec=importlib.util.spec_from_file_location('pinned_p0_models',path/'models.py')
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module,json.loads((path/'inputs.json').read_text(encoding='utf-8')),checks


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--p0-dir',required=True,type=Path)
    args=parser.parse_args(); started=datetime.now(timezone.utc).isoformat(); start=time.perf_counter()
    cfg=json.loads((ROOT/'inputs.json').read_text(encoding='utf-8'))
    p0,old,checks=verified_p0(args.p0_dir)
    old_rows=[x for x in p0.costs(old) if x['quantity']==1000 and x['retail_usd'] in (399,499)]
    sensitivity=[]
    for probe in (32,52,65,69,90):
        for y in (0.90,0.94,0.97):
            test=copy.deepcopy(old); test['bom'][0]['usd_each'][2]=probe; test['yield'][2]=y
            for r in p0.costs(test):
                if r['quantity']==1000 and r['retail_usd'] in (399,499):
                    sensitivity.append(dict(probe_usd=probe,yield_fraction=y,**r))
    costs=[full_system(cfg,route,zones,1000) for zones in (1,10) for route in ('A1','A2','B')]
    prototype=full_system(cfg,'B',10,1000,'prototype_cost_assumptions')
    crosses=[]
    for zones in (1,10):
        a=full_system(cfg,'A1',zones,1000)
        for scenario in cfg['custom_scenarios']:
            b=full_system(cfg,'B',zones,1000,scenario)
            crosses.append(dict(gateway_zones=zones,custom_scenario=scenario,
                                nre_a=a['fixed_nre'],nre_b=b['fixed_nre'],
                                variable_a=a['variable_3y_ex_recoverable_gst'],variable_b=b['variable_3y_ex_recoverable_gst'],
                                conditional_crossover_units=crossover(a['fixed_nre'],b['fixed_nre'],a['variable_3y_ex_recoverable_gst'],b['variable_3y_ex_recoverable_gst'])))
    ceilings=[]
    # Solve continuous per-probe cost ceiling where B total <= A total at a given sold volume.
    for q in (100,500,1000,10000):
        a=full_system(cfg,'A1',10,q)
        def b_at(probe):
            c=copy.deepcopy(cfg); c['custom_scenarios']['target_cost_unquoted']['probe']=probe
            return full_system(c,'B',10,q)['fully_allocated_3y_ex_gst']
        slope=(b_at(100)-b_at(0))/100
        ceiling=(a['fully_allocated_3y_ex_gst']-b_at(0))/slope
        ceilings.append(dict(sold_quantity=q,probe_price_ceiling_usd=ceiling,feasible_nonnegative=ceiling>=0,
                             conditional_on='nonprobe73.3 yield.97 other stated costs; not a quote'))
    stresses=[]
    for prob in (0,0.15,0.5):
        for yield_b in (0.90,0.94,0.97):
            c=copy.deepcopy(cfg); c['custom_scenarios']['target_cost_unquoted']['yield']=yield_b
            a=full_system(c,'A1',10,1000,overrides={'replacement_probability_per_point_3y':prob})
            b=full_system(c,'B',10,1000,overrides={'replacement_probability_per_point_3y':prob})
            stresses.append(dict(probability=prob,yield_b=yield_b,a=a['fully_allocated_3y_ex_gst'],b=b['fully_allocated_3y_ex_gst'],
                                crossover=crossover(a['fixed_nre'],b['fixed_nre'],a['variable_3y_ex_recoverable_gst'],b['variable_3y_ex_recoverable_gst'])))
    a142=full_system(cfg,'A1',10,1000,overrides={'sensecap_s2105':142})
    btarget=full_system(cfg,'B',10,1000)
    asymmetric_b=full_system(cfg,'B',10,1000,overrides={'replacement_probability_per_point_3y':0.5,'custom_electronics_failure_probability_3y':0.2})
    base_a=full_system(cfg,'A1',10,1000)
    extras={}
    for label,override in {'no_duty':{'duty_rate':0},'site_calibration_200':{'site_calibration':200},
        'cloud_fee_reserve_5_year':{'local_api_per_zone_year':5},'commercial_overhead_double':{
        'sales_admin_per_zone_once':60,'liability_compliance_reserve_per_zone_year':24}}.items():
        extras[label]=[full_system(cfg,r,10,1000,overrides=override) for r in ('A1','B')]
    write('cost_results.json',dict(status='SCENARIO_ARITHMETIC_NOT_QUOTES',p0_original_1000=old_rows,p0_sensitivity=sensitivity,
        full_system=costs,prototype_cost_at_1000_sales_for_nre_only=prototype,crossovers=crosses,probe_ceilings=ceilings,
        full_bundle_399_499=[retail_bundle(cfg,c,p,ch) for c in costs for p in (399,499) for ch in ('direct','dealer')],
        replacement_yield_sensitivity=stresses,
        asymmetric_custom_failure_stress=dict(a=base_a,b=asymmetric_b,
          conditional_crossover=crossover(base_a['fixed_nre'],asymmetric_b['fixed_nre'],base_a['variable_3y_ex_recoverable_gst'],asymmetric_b['variable_3y_ex_recoverable_gst'])),
        additional_scenarios=extras,
        published_10plus_sensecap_price_sensitivity=dict(a142=a142,
          conditional_crossover=crossover(a142['fixed_nre'],btarget['fixed_nre'],a142['variable_3y_ex_recoverable_gst'],btarget['variable_3y_ex_recoverable_gst'])),
        cost_target_volume_warning='434 or similar algebraic crossover does not prove thousand-unit target BOM is obtainable below 1000 units, or at any volume.',
        local_vs_cloud_reserve_3y_per_zone_usd=15,
        gateway_sale_end_extra_usd_per_zone={'standalone':10*1.05*1.025,'shared10':10*1.05*1.025/10},
        ecowitt_upper_price_3y_shared10=full_system(cfg,'A2',10,1000,overrides={'wh51l_1m_displayed':52.99})))
    future_budget=dict(six_pairs_each_family_samples=12*146+12*65,shared_lab_access_and_reference_instruments=2400,
                       labour_120h_at35=120*35,consumables_transport=1200,contingency=1000)
    write('calibration_design_counts.json',dict(**calibration_counts(cfg['calibration_plan']),
         reference_synthetic_example=point_reference(150,130,100,1), scientific_observations=0,
         future_budget_usd_assumptions=future_budget,future_budget_total_usd=sum(future_budget.values()),
         future_budget_total_aud=sum(future_budget.values())/cfg['fx']['usd_per_aud'],
         future_budget_high_case_200h_plus_extra3000_usd=sum(future_budget.values())+80*35+3000,
         confirmatory_reserve_usd_assumption=18000,
         combined_independent_validation_nre_model_reserve_usd=cfg['assumptions']['common_independent_validation_nre'],
         confirmatory_holdout_packs_if_six_per_stratum=18*6,
         confirmatory_holdout_visits_per_family_if_six_per_stratum=18*6*12))
    mapped={f:adapt(fixture(f),'2026-12-09T20:05:00Z') for f in ('sensecap_s2105','ecowitt_wh51l','custom_sen0604')}
    write('fixture_results.json',mapped)
    write('upstream_verification.json',dict(pr224=pins_sha(),files=checks,old_tests_rerun=False))
    log=io.StringIO(); suite=unittest.defaultTestLoader.discover(str(ROOT),pattern='test_research.py')
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (ROOT/'evidence'/'test_output.txt').write_text(log.getvalue(),encoding='utf-8')
    write('test_results.json',dict(started_utc=started,finished_utc=datetime.now(timezone.utc).isoformat(),
        python=platform.python_version(),platform=platform.platform(),host=platform.node(),
        tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),
        elapsed_seconds=time.perf_counter()-start,success=result.wasSuccessful(),
        scope='New P0.5 arithmetic and invented post-decoder fixtures only; no live device, physical calibration, or production test',
        added_spend_aud=0,network_calls_in_runner=0,hardware_observations=0))
    print(json.dumps(dict(tests=result.testsRun,success=result.wasSuccessful(),costs=[dict(route=x['route'],zones=x['gateway_zones'],usd=round(x['fully_allocated_3y_ex_gst'],2)) for x in costs],crossovers=crosses,ceilings=ceilings),indent=2))
    return 0 if result.wasSuccessful() else 1


def pins_sha():
    return json.loads((ROOT/'upstream_pins.json').read_text(encoding='utf-8'))['pr224']


if __name__=='__main__': raise SystemExit(main())
