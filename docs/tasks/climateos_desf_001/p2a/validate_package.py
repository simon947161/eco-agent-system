"""Offline P2-A evidence/design checks. Never fetch, fit, or run a real model."""
import copy, hashlib, json, math, re, sys, time, tracemalloc
from pathlib import Path
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parent
OUTPUTS={'evidence/manifest.json','evidence/package_checks.json'}
def load(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8'))
def guard_gate(g):
    assert g['status']=='P2B_HOLD' and g['execution_authorized'] is False
    assert g['data_status']=='DATA_NOT_READY' and g['scientific_status']=='SCIENCE_PENDING'
    assert g['actual_download_budget_authorized_bytes']==0
    assert g['selected_files']==[] and g['selected_station_ids']==[]
    assert g['exact_input_bytes'] is None and g['exact_calendar_splits'] is None
    assert not g['forecast_claim_authorized'] and not g['mci_enabled'] and not g['feedwatch_replication_enabled']
    assert sum(g['depth_weights_mm'])==900
    assert g['purge_each_side_days']>=g['max_feature_lookback_days']+max(g['lead_days'])
    assert g['proposed_caps']['max_daily_layer_records']==g['proposed_caps']['max_stations']*g['proposed_caps']['max_layers']*g['proposed_caps']['max_daily_dates_per_station']
def guard_profile(intervals):
    assert intervals and intervals[0][0]==0 and intervals[-1][1]==90
    cursor=0
    for lo,hi in intervals:
        assert lo==cursor and hi>lo
        cursor=hi
def guard_target(s):
    if s['admitted']:
        assert s['rights_status'] not in ['UNKNOWN',None]
        assert s['coverage_fraction'] is not None and s['coverage_fraction']>=0.9
        assert s['independence_status']=='VERIFIED_INDEPENDENT'
        guard_profile(s['depth_intervals_cm'])
def haversine(la1,lo1,la2,lo2):
    p,q=math.radians(la1),math.radians(la2)
    a=math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(math.radians(lo2-lo1)/2)**2
    return round(12742.0176*math.asin(min(1,math.sqrt(a))),2)
def rejected(call):
    try:call()
    except (AssertionError,TypeError):return
    raise AssertionError('invalid input was not rejected')

def main():
    start=time.perf_counter(); cpu=time.process_time(); tracemalloc.start()
    results=[]
    def check(name,fn):
        try:fn();results.append({'name':name,'status':'PASS'})
        except Exception as e:results.append({'name':name,'status':'FAIL','error':str(e) or type(e).__name__})
    def require(condition):assert condition
    g=load('p2b_gate.json'); sj=load('stations.json'); stations=sj['stations']; sources=load('sources.json')['sources']; m=load('evidence/metadata_results.json')
    check('P2B authorization and size gates',lambda:guard_gate(g))
    bad=copy.deepcopy(g);bad['execution_authorized']=True
    check('reject unauthorized execution',lambda:rejected(lambda:guard_gate(bad)))
    badsize=copy.deepcopy(g);badsize['exact_input_bytes']=104857600
    check('reject cap masquerading as known exact data size',lambda:rejected(lambda:guard_gate(badsize)))
    check('source identifiers unique',lambda:require(len({s['id'] for s in sources})==len(sources)==14))
    check('station identifiers unique and family counts',lambda:require(len({s['id'] for s in stations})==len(stations)==26 and {x:sum(s['source_id']==x for s in stations) for x in ['OZNET','FF','COSMOZ']}=={'OZNET':10,'FF':12,'COSMOZ':4}))
    check('all candidates map to canonical source',lambda:require(all(s['source_id'] in {v['id'] for v in sources} for s in stations)))
    check('no candidate silently admitted',lambda:require(all(not s['admitted'] for s in stations) and all(not s['target_admitted'] for s in sources)))
    for s in stations:guard_target(s)
    badtarget=copy.deepcopy(stations[0]);badtarget['admitted']=True
    check('reject candidate with unknown rights and missing QC',lambda:rejected(lambda:guard_target(badtarget)))
    check('selected OzNet nonoverlapping depth supports',lambda:[guard_profile(s['depth_intervals_cm']) for s in stations if s['source_id']=='OZNET'])
    check('reject overlapping surface double count',lambda:rejected(lambda:guard_profile([[0,8],[0,30],[30,60],[60,90]])))
    check('reject bottom-layer extrapolation',lambda:rejected(lambda:guard_profile([[0,30],[30,60],[60,100]])))
    check('storage dimensional arithmetic',lambda:require(math.isclose(sum(w*0.2 for w in g['depth_weights_mm']),180.0) and math.isclose(9/900,0.01)))
    ffs=[s for s in stations if s['source_id']=='FF']
    check('FF point percentages are not interval theta',lambda:require(all(s['depth_intervals_cm'] is None for s in ffs)))
    pairs={s['id']:s for s in stations}
    check('same-name Kyeamba not deduplicated',lambda:require(pairs['FF:kyeamba']['latitude']!=pairs['FF:murray-kyeamba']['latitude'] and pairs['FF:kyeamba']['display_depths_cm']!=pairs['FF:murray-kyeamba']['display_depths_cm']))
    check('Bookham unverified coordinates stay null',lambda:require(pairs['FF:bookham']['latitude'] is None and pairs['FF:bookham']['distance_km_to_representative'] is None))
    check('CosmOz dynamic support cannot become rootzone target',lambda:require(all(s['depth_intervals_cm'] is None and not s['admitted'] for s in stations if s['source_id']=='COSMOZ')))
    check('Cooma optional only',lambda:require(pairs['OZNET:M1']['optional_only'] and len(sj['canonical_points'])==4))
    def distances():
        for s in stations:
            if s['latitude'] is None:continue
            assert -90<=s['latitude']<=90 and -180<=s['longitude']<=180
            for p in sj['canonical_points']:
                assert s['distance_km_to_representative'][p['name']]==haversine(s['latitude'],s['longitude'],p['latitude'],p['longitude'])
    check('all coordinate distances independently recalculated',distances)
    check('distance sanity at equator and identical point',lambda:require(haversine(0,0,0,1)==111.20 and haversine(-35,147,-35,147)==0))
    check('actual metadata counts and no real execution',lambda:require(m['admitted_rootzone_targets']==0 and m['real_models_run']==0 and m['historical_observation_archives_downloaded']==0 and m['p2b_started'] is False and m['ff_map_records']=={'riverina':25,'murray':19} and m['cosmoz_api_total_records']==34))
    receipts=load('evidence/http_inspection.json')['receipts']
    check('successful HTTP response digest format and size',lambda:require(all(re.fullmatch('[0-9a-f]{64}',r['sha256']) and r.get('bytes',r.get('bytes_read',0))<=524288 for r in receipts if 'sha256' in r)))
    def links():
        for path in ROOT.glob('*.md'):
            for target in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
                if target.startswith(('https://','http://','#')):continue
                target=target.split('#')[0]
                assert (ROOT/target).exists() or target in OUTPUTS,(path.name,target)
    check('relative document links resolve',links)
    def pinned():
        t=(ROOT/'README.md').read_text(encoding='utf-8')
        for sha in ['c1e762091e46227af7a1857abaa22239dbde5e7c','10e08fa842e00b73baaeafb5090da5ddae505caf','c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8','86fc57dba0d6da357888932c2f7f2bbaa7ef6bb3','10f739581eb03d0cac71b6a1e35c182a8be4e7a1']:
            assert sha in t
    check('fixed upstream references retained',pinned)
    paths=sorted(p for p in ROOT.rglob('*') if p.is_file() and p.relative_to(ROOT).as_posix() not in OUTPUTS and '__pycache__' not in p.parts)
    manifest={'schema_version':1,'scope':'All static package files; excludes this manifest and generated package_checks.json to avoid recursive digests. Git fixed HEAD binds the complete tree.','files':[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths]}
    if '--write-evidence' not in sys.argv:
        check('static evidence file hashes match manifest',lambda:require(load('evidence/manifest.json')==manifest))
    else:
        (ROOT/'evidence/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        check('static evidence file hashes match manifest',lambda:require(load('evidence/manifest.json')==manifest))
    report={'checked_utc':datetime.now(timezone.utc).isoformat(),'scope':'Offline package/design consistency and rejection tests; NOT real-data scientific validation','status':'PASS' if all(r['status']=='PASS' for r in results) else 'FAIL','checks':results,'check_count':len(results),'scientific_status':'SCIENCE_PENDING','data_status':'DATA_NOT_READY','model_runs':0,'tracked_resource_scope':'this validation process only; traced Python allocation is not whole-process RAM','wall_seconds':time.perf_counter()-start,'cpu_seconds':time.process_time()-cpu,'peak_python_traced_bytes':tracemalloc.get_traced_memory()[1],'static_file_count':len(paths),'static_bytes':sum(p.stat().st_size for p in paths)}
    if '--write-evidence' in sys.argv:
        (ROOT/'evidence/package_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
    return 0 if report['status']=='PASS' else 1
if __name__=='__main__':sys.exit(main())
