"""Standard-library independent arithmetic, provenance and catalogue verification."""
import copy, datetime as dt, hashlib, json, math, re, statistics, time
from pathlib import Path
from build import audit_live
HERE=Path(__file__).resolve().parent
checks=[]
def check(name,condition):
    checks.append({'name':name,'status':'PASS' if condition else 'FAIL'})
    if not condition:raise AssertionError(name)
def equal(a,b):return (a is None and b is None) or (a is not None and b is not None and abs(a-b)<1e-9)
def read(name):return json.loads((HERE/name).read_text(encoding='utf8'))
def verify():
    t=time.perf_counter();cpu=time.process_time();page=(HERE/'prototype.html').read_text(encoding='utf8')
    data=json.loads(re.search(r'id="frozen">(.*?)</script>',page,re.S)[1])
    live={'history':data,'checkedAt':read('evidence/input_audit.json')['checked_at']}
    audit=audit_live(live);check('32 raw/view arrays reverified from embedded raw bytes',audit['array_checks']==32)
    for name,change in [('gzip hash',lambda x:x['history']['evidence']['receipt']['files'].__setitem__('input.json.gz','0'*64)),
      ('raw parity',lambda x:x['history']['sites']['Tumut']['rain'].__setitem__(0,99)),
      ('duplicate date',lambda x:x['history']['dates'].__setitem__(1,x['history']['dates'][0])),
      ('canonical coordinate',lambda x:x['history']['sites']['Batlow'].__setitem__('coords',[0,0]))]:
        bad=copy.deepcopy(live);change(bad)
        try:audit_live(bad)
        except ValueError:check('reject corrupt '+name,True)
        else:check('reject corrupt '+name,False)
    actual=read('evidence/actual_results.json')
    check('Results bind compiled source hash',actual['source_sha256']==hashlib.sha256((HERE/'prototype.html').read_bytes()).hexdigest())
    for case in actual['results']:
        q=case['query'];r=case['result'];pairs=[];days=data['dates']
        # Independent implementation using datetime and the archived arrays, not engine.js.
        for name in sorted(data['sites']):
            s=data['sites'][name]
            for index,date in enumerate(days):
                target=(dt.date.fromisoformat(date)+dt.timedelta(days=q['lag'])).isoformat()
                if target not in days:continue
                temperature=s['tmax'][index];rain=s['rain'][index];value=s[q['response']][days.index(target)]
                if None in (temperature,rain,value):continue
                elevation=s['grid']['elevation'];month=int(date[5:7]);son=9<=month<=11
                match=(q['temperature']-q['tolerance']<=temperature<=q['temperature']+q['tolerance'] and q['rainfallMin']<=rain<=q['rainfallMax'] and q['elevationMin']<=elevation<=q['elevationMax'] and son)
                group='API elevation <500 m' if elevation<500 else ('API elevation 500–<1000 m' if elevation<1000 else 'API elevation ≥1000 m')
                pairs.append(dict(site=name,date=date,responseDate=target,value=value,matched=match,group=group))
        if q['lag']==90:
            check('Independent90d no date pairs',len(pairs)==0 and r['status']=='NOT_IDENTIFIABLE' and r['matched']['mean'] is None);continue
        archived=sorted((x['site'],x['date'],x['responseDate'],x['value'],x['matched'],x['group']) for x in r['rows'])
        independent=sorted((x['site'],x['date'],x['responseDate'],x['value'],x['matched'],x['group']) for x in pairs)
        check(case['name']+' all per-pair values/dates',archived==independent)
        for key,pool in [('matched',[x for x in pairs if x['matched']]),('unmatched',[x for x in pairs if not x['matched']]),('baseline',pairs)]:
            expected=statistics.fmean(x['value'] for x in pool) if pool else None
            check(case['name']+' '+key+' count/mean',r[key]['n']==len(pool) and equal(r[key]['mean'],expected))
            check(case['name']+' '+key+' dates',r[key]['dates']==sorted({x['date'] for x in pool}) and r[key]['response_dates']==sorted({x['responseDate'] for x in pool}))
        for group in r['groups']:
            pool=[x for x in pairs if x['group']==group['group']]
            m=[x['value'] for x in pool if x['matched']];u=[x['value'] for x in pool if not x['matched']]
            difference=statistics.fmean(m)-statistics.fmean(u) if m and u else None
            check(case['name']+' group '+group['group'],group['matched']['n']==len(m) and group['unmatched']['n']==len(u) and equal(group['difference'],difference))
    cat=read('evidence_catalog.json');registry=read('layer_registry.json');schema=read('evidence.schema.json')
    required=schema['$defs']['asset']['required'];ids=[a['id'] for a in cat['assets']]
    check('Unique37 evidence ids',len(ids)==len(set(ids))==37)
    for a in cat['assets']:
        check('Catalogue contract '+a['id'],all(k in a for k in required) and bool(re.fullmatch('[a-f0-9]{40}',a['canonical_ref'])) and a['source_type'] in registry['source_types'] and a['availability'] in ['available_bytes','metadata-only','restricted','missing'])
        check('No accidental admission '+a['id'],not a['validation_eligible'] and (not a['exploration_eligible'] or (a['licence']['status']=='permitted' and a['availability']=='available_bytes')))
    check('Only ERA5 is executable layer',len(registry['layers'])==1 and registry['layers'][0]==next(a for a in cat['assets'] if a['id']=='era5-four-site'))
    check('Registry/catalog embedded without stale copy',registry==json.loads(re.search(r'id="rx-registry">(.*?)</script>',page,re.S)[1]) and cat==json.loads(re.search(r'id="rx-evidence">(.*?)</script>',page,re.S)[1]))
    check('Unknown site/native orography retained',all(s['measured_site_elevation_m'] is None and s['native_grid_orography_m'] is None for s in registry['canonical_sites']))
    check('No external script/fetch source',not re.search(r'<script[^>]*src=',page) and 'await fetch(' not in page and "connect-src 'none'" in page)
    check('Frozen gates intact',registry['frozen']=={'DESF_P2_B':True,'C1':True,'PR187':True,'P1_contour_increment':'ZERO_IN_TESTED_CASE'})
    result={'status':'PASS','checks':len(checks),'records':checks,'cpu_seconds':time.process_time()-cpu,'elapsed_seconds':time.perf_counter()-t,
      'schema_check':'Required keys, source enums, identity, permissions and linked-layer invariants; not a full general JSON Schema validator',
      'numeric_tolerance':1e-9,'scientific_validation':'NOT_ESTABLISHED'}
    (HERE/'evidence/independent_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:v for k,v in result.items() if k!='records'}))
if __name__=='__main__':verify()
