"""Offline evidence checks for a stopped C1 run; not scientific validation."""
from pathlib import Path
from datetime import datetime
import hashlib,json,re,sys
R=Path(__file__).resolve().parent
checks=[]
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def check(name,ok):
 checks.append({'name':name,'passed':bool(ok)})
 if not ok:raise AssertionError(name)
p=read('protocol.json');f=read('evidence/protocol_freeze.json');a=read('evidence/authority.json')
h=read('evidence/http_inspection.json');m=read('evidence/metadata_facts.json');d=read('acquisition_decision.json');r=read('results.json');b=read('evidence/resource_receipt.json');g=read('prerequisite_gates.json')
check('protocol_hash_matches_public_freeze',hashlib.sha256((R/'protocol.json').read_bytes()).hexdigest()==f['sha256']=='264b5965be4a27e50f00e9d8cf603b95feb4177a4544c3b03852fb186b9057ef')
check('release_and_parent_fixed',a['release']['id']==7508944755 and p['parent_head']=='d790061a2c2530b652be14f40802cfe39b329b7c')
comments={x['id']:x for x in a['comments']}
check('ack_then_freeze_then_inspection',datetime.fromisoformat(comments[7508984276]['created_at'])<datetime.fromisoformat(comments[7509029577]['created_at'])<datetime.fromisoformat(h[0]['start_utc']))
check('stop_receipt_after_timeout',datetime.fromisoformat(comments[7509053434]['created_at'])>datetime.fromisoformat(h[-1]['end_utc']))
check('exact_declared_date_periods',p['baseline']==['2012-01-01','2016-12-31'] and p['gap']==['2017-01-01','2017-12-31'] and p['exploratory_audit']==['2018-01-01','2019-12-31'])
check('onset_leap_and_pairing_frozen',all(p['events'][x] for x in ['onset','recovery','missingness','separation','paired_channels','boundary_difference']) and 'February 29' in p['seasonal_reference']['calendar'])
check('no_untouched_test_or_depth_aggregation',p['untouched_test_claim'] is False and p['depth_aggregation'] is False)
check('daily_and_event_gates_preserved',p['daily_quality']['min_valid_half_hours']==36 and p['daily_quality']['max_consecutive_invalid_slots']==12 and p['daily_quality']['annual_min_valid_fraction']==0.9 and p['daily_quality']['max_consecutive_invalid_days']==30 and p['seasonal_reference']['minimum_effective_years_per_window']==5 and p['events']['minimum_complete_separated_events']==3)
check('two_metadata_attempts_only',len(h)==2 and [x['id'] for x in h]==['gingin_das_current','gingin_release_current'])
check('DAS_success_then_timeout_is_recorded',h[0].get('status')==200 and not h[0].get('error') and 'timed out' in h[1].get('error',''))
check('no_values_in_HTTP_requests',all(x['observation_values_requested'] is False and x['authenticated'] is False and '.ascii' not in x['url'] and '.dods' not in x['url'] and not x['url'].endswith('.nc') for x in h))
check('fresh_DAS_identity_matches_fixed_prior',m['audit']['source_sha256']==h[0]['sha256']==m['audit']['prior_PR214_DAS_sha256'] and h[0]['bytes_read']==118000)
check('recorded_metadata_bytes_not_bulk_data',sum(x.get('bytes_read',0) for x in h)==b['metadata_body_bytes_successfully_read']==118000)
check('10cm_channels_and_units_exact',all(m[n]['height']=='-0.10m' and m[n]['instrument']=='Campbell Scientific CS616' and m[n]['units']=='m^3/m^3' for n in ['Sws_10cma','Sws_10cmb']))
check('coverage_is_provider_metadata_not_daily_result',m['Sws_10cma']['coverage_L3']=='95%' and m['Sws_10cmb']['coverage_L3']=='94%' and r['daily_valid_fraction'] is None)
check('QC_does_not_fabricate_flag_meanings',all('flag_meanings' not in m[n] and 'flag_values' not in m[n] for n in ['Sws_10cma_QCFlag','Sws_10cmb_QCFlag']) and next(x for x in g['gates'] if x['id']=='G07')['status']=='BLOCKED')
check('AWST_does_not_silently_become_UTC',m['NC_GLOBAL']['time_zone']=='Australia/Perth' and next(x for x in g['gates'] if x['id']=='G08')['status']=='BLOCKED')
check('licence_is_metadata_pass_not_science_pass',m['NC_GLOBAL']['license_name']=='CC BY 4.0' and next(x for x in g['gates'] if x['id']=='G01')['status']=='PASS_METADATA' and g['decision']=='STOP_PREREQUISITES')
check('all_five_scientific_prerequisites_block',all(next(x for x in g['gates'] if x['id']==i)['status']=='BLOCKED' for i in ['G04','G05','G06','G07','G08']))
check('no_larger_acquisition_request_or_approval',d['candidate_slice_urls']==d['approved_observation_urls']==[] and d['candidate_time_indices'] is None and d['estimated_larger_slice_bytes'] is None and d['larger_slice_authorized'] is False)
check('zero_new_observation_requests_and_bytes',d['new_observation_requests']==d['new_observation_bytes']==p['new_observation_bytes_authorized']==r['new_observations']==0)
check('no_automatic_retry_or_pivot',d['no_retry_after_stop'] is True and d['automatic_pivot'] is False and len(d['metadata_requests_not_sent'])==2)
check('not_computed_is_not_zero_events',all(r[k] is None for k in ['daily_valid_fraction','baseline_valid_years_by_window','complete_separated_event_count','paired_event_count','median_onset_difference_days','median_confirmation_difference_days','sensitivity_results']))
check('event_gate_not_misreported_as_failure',r['three_event_criterion_result']==r['seven_day_boundary_criterion_result']=='NOT_EVALUATED' and r['empirical_feasibility_status']=='NOT_COMPUTED')
check('no_old_sample_relabelled_as_new',r['previous8row_result_reused_as_new_result'] is False)
check('no_model_fitting_or_claims',r['model_runs']==r['fitting_runs']==0 and all(r[x] is False for x in ['forecast_skill_claim','contour_increment_claim','ecological_health_claim','root_zone_claim']))
check('P2B_stays_HOLD',r['original_p2b']=='HOLD / DATA_NOT_READY / SCIENCE_PENDING')
check('worker_memory_enforced_and_below_cap',all(x['memory_limit_enforced_bytes']==536870912 and x['peak_commit_bytes']<536870912 and x['peak_working_set_bytes']<536870912 and x['job_active_process_limit']==x['worker_threads']==1 for x in h))
check('elapsed_and_spend_cap',b['elapsed_seconds']<1800 and b['incremental_spend_AUD']==0)
check('slice_limit_not_spent_on_unapproved_data',b['new_observation_slice_bytes']==0 and b['full_nc_files_downloaded']==0)
off=read('evidence/offline_resources.json')
check('offline_worker_guarded',all(x['memory_limit_enforced_bytes']==536870912 and x['peak_commit_bytes']<536870912 and x['worker_threads']==x['job_active_process_limit']==1 for x in off))
for path in R.glob('*.md'):
 for target in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf8')):
  if '://' not in target and not target.startswith('#'):check('link:'+path.name+':'+target,(path.parent/target.split('#')[0]).exists())
manifest=read('evidence/manifest.json');excluded={'evidence/manifest.json','evidence/package_checks.json'}
actual={x.relative_to(R).as_posix() for x in R.rglob('*') if x.is_file() and '__pycache__' not in x.parts}
check('exact_manifest_inventory',actual-excluded=={x['path'] for x in manifest['files']})
check('output_below_10MiB',sum((R/x).stat().st_size for x in actual)<10485760)
check('no_NetCDF_or_data_slice_deliverable',all(Path(x).suffix in ['.md','.py','.json'] for x in actual))
for x in manifest['files']:
 raw=(R/x['path']).read_bytes();check('hash:'+x['path'],len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256'])
out={'status':'PASS','checks_passed':len(checks),'checks_failed':0,'scope':'Offline evidence/scope integrity, including expected prerequisite STOP; not scientific feasibility or successful data acquisition','checks':checks}
if '--write-result' in sys.argv:(R/'evidence/package_checks.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
print(json.dumps({'status':'PASS','checks_passed':len(checks),'checks_failed':0,'C1':'PREREQUISITE_BLOCKED','events':'NOT_COMPUTED'}))
