"""Offline evidence integrity and scope checks. No network, models or fitting.
Run: python validate_package.py
Use --write-result to save this run as evidence/package_checks.json.
"""
import hashlib, json, math, re, sys
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parent
checks=[]
def read(name): return json.loads((ROOT/name).read_text(encoding='utf8'))
def check(name,condition):
    checks.append({'name':name,'passed':bool(condition)})
    if not condition: raise AssertionError(name)

g=read('scope_gate.json');s=read('sources.json')['sources'];h=read('evidence/http_inspection.json')
r=read('evidence/inspection_results.json');a=read('evidence/authority.json');b=read('evidence/resource_receipt.json')
check('original_endpoint_remains_not_ready',g['data_status']=='DATA_NOT_READY' and g['science_status']=='SCIENCE_PENDING')
check('no_p2b_or_endpoint_change_authorized',g['p2b_status']=='HOLD' and g['execution_authorized'] is False and g['endpoint_revision_approved'] is False)
check('no_selected_p2b_files_or_admitted_targets',g['selected_p2b_files']==g['admitted_targets']==[] and g['p2b_exact_input_bytes'] is None)
check('frozen_protocol_minimums',g['frozen_minimums']=={'purge_each_side_days':372,'min_train_years':10,'min_validation_years':3,'min_test_years':3,'min_test_event_groups':30,'min_complete_recoveries':10,'min_spatial_groups':3})
check('unique_source_ids',len({x['id'] for x in s})==len(s))
check('all_four_routes_present',{x['route'] for x in s}==set('ABCD'))
check('all_requested_networks_screened',{'A_OZNET','B_GINGIN','B_SASMAS','B_ISMN','B_AGVIC','B_SFS','B_WIMMERA','C_COSMOZ','C_FF','C_FLOW','C_VEG','D_SMIPS','D_AWRA','D_ERA5','D_SAT'}<={x['id'] for x in s})
check('no_candidate_silently_admitted',all(x['target_admitted'] is False and x['next_execution_authorized'] is False for x in s))
check('rights_and_calibration_and_independence_recorded',all(set(x['rights'])=={'research_use','redistribution'} and x['qc_calibration'] and x['independence'] and x['blockers'] for x in s))
check('source_to_http_evidence_integrity',all(y in {x['id'] for x in h} for x in s for y in x['evidence_ids']))
raw=(ROOT/'evidence/gingin_8row_sample.txt').read_bytes()
check('sample_byte_hash_matches',len(raw)==r['response_bytes']==2793 and hashlib.sha256(raw).hexdigest()==r['response_sha256'])
section=raw.decode().split('---------------------------------------------')[1]
names=['Sws_10cma','Sws_10cma_QCFlag','Sws_80cma','Sws_80cma_QCFlag']
values={}
for n in names:
    part=section.split(n+'.'+n+'[8][1][1]\n')[1].split(n+'.time')[0]
    values[n]=[float(x) for x in re.findall(r'\[\d+\]\[0\], ([^\n]+)',part)]
check('exactly_eight_rows_per_requested_channel',all(len(x)==8 for x in values.values()) and len(r['rows'])==8)
check('raw_sample_equals_reported_rows',all(values[n][i]==r['rows'][i][n] for n in names for i in range(8)))
check('sample_values_finite_and_in_file_range',all(math.isfinite(x) and 0<=x<=0.25 for n in [names[0],names[2]] for x in values[n]))
check('sample_qc_codes_zero',all(x==0 for n in [names[1],names[3]] for x in values[n]))
check('sample_statistics_recomputed',all(r['summaries'][n]['n']==8 and r['summaries'][n]['min']==min(values[n]) and r['summaries'][n]['max']==max(values[n]) and math.isclose(r['summaries'][n]['mean'],sum(values[n])/8,abs_tol=1e-12) for n in names))
times=[float(x) for x in re.search(r'\ntime\[8\]\n([^\n]+)',section)[1].split(',')]
check('sample_half_hour_intervals',len(times)==8 and all(abs((v-u)*86400-1800)<1e-5 for u,v in zip(times,times[1:])) )
check('sample_is_inspection_not_validation',r['empirical_skill_calculated'] is False and r['target_admitted'] is False and r['indices']==[120000,120007])
check('sample_attribution_and_license_present',r['license']=='CC BY 4.0' and '10.25901/bff6-n141' in r['attribution'])
check('read_only_unauthenticated_requests',all(x['method'] in ['GET','HEAD'] and x['authenticated'] is False for x in h))
check('per_request_caps_respected',all(x.get('bytes_read',0)<=x['limit_bytes'] and not x.get('error') for x in h))
check('metadata_and_sample_bytes_recomputed',sum(x.get('bytes_read',0) for x in h)==b['inspector_body_bytes'] and b['inspector_body_bytes']<8*1024*1024)
check('only_one_small_observation_response',sum('inspection_sample_' in x['scope'] for x in h)==1 and next(x['bytes_read'] for x in h if 'inspection_sample_' in x['scope'])==2793)
check('HEAD_hash_not_misreported_as_file_hash',all(x['bytes_read']==0 and x['sha256'] is None for x in h if x['method']=='HEAD'))
check('login_redirect_query_redacted',all('state=' not in x.get('final_url','') and 'nonce=' not in x.get('final_url','') for x in h))
check('ACK_before_first_inspection',datetime.fromisoformat(a['ack']['created_at'])<min(datetime.fromisoformat(x['start_utc']) for x in h))
check('A_within_quarter_and_local_cap',b['oznet_investigation_seconds']<=180 and b['oznet_investigation_seconds']<=b['elapsed_seconds_as_of_package']/4)
check('half_day_and_zero_incremental_spend',b['elapsed_seconds_as_of_package']<=14400 and b['incremental_spend_AUD']==0)
oz=read('evidence/oznet_all10_index.json')
check('ten_existing_OzNet_candidates_parsed',len(oz)==10 and len({x['station'] for x in oz})==10)
check('archive_labels_not_observation_coverage',all(x['valid_observation_coverage'] is None for x in oz))
check('K14_gap_not_hidden',next(x for x in oz if x['station']=='K14')['missing_year_labels_within_span']==[2012,2013,2014])
for path in ROOT.glob('*.md'):
    for target in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf8')):
        if '://' not in target and not target.startswith('#'):
            check('relative_link:'+path.name+':'+target,(path.parent/target.split('#')[0]).exists())
manifest=read('evidence/manifest.json')
actual={str(p.relative_to(ROOT)).replace('\\','/') for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
excluded={'evidence/manifest.json','evidence/package_checks.json'}
check('manifest_exact_inventory',actual-excluded=={x['path'] for x in manifest['files']})
check('no_bulk_or_unlicensed_source_files',all(Path(x).suffix in ['.md','.json','.py','.txt'] for x in actual) and all((ROOT/x).stat().st_size<200000 for x in actual))
for x in manifest['files']:
    data=(ROOT/x['path']).read_bytes()
    check('artifact_hash:'+x['path'],len(data)==x['bytes'] and hashlib.sha256(data).hexdigest()==x['sha256'])
out={'status':'PASS','checks_passed':len(checks),'checks_failed':0,'scope':'Offline evidence integrity and bounded sample parsing; not empirical validation, not full historical quality assessment','checks':checks}
if '--write-result' in sys.argv:(ROOT/'evidence/package_checks.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
print(json.dumps({'status':out['status'],'checks_passed':len(checks),'checks_failed':0,'sample_rows':8,'admitted_targets':0}))
