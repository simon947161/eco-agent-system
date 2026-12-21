"""Read-only audit of pinned existing artifacts; writes only the requested receipt.

Usage: python audit_data.py --pr217 DIR --live FILE --viewer FILE --receipt FILE
No downloads, collector execution, model fitting or production writes.
"""
import argparse, copy, datetime as dt, hashlib, importlib.util, json, re, sys, time
from pathlib import Path
sys.dont_write_bytecode = True

def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['pr217','live','viewer','receipt']:p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args(); start=dt.datetime.now(dt.timezone.utc); clock=time.perf_counter();cpu=time.process_time(); checks=[]
    def check(name,ok):
        checks.append({'name':name,'pass':bool(ok)})
        if not ok:raise AssertionError(name)
    pins={'build.py':'d897dfbdde7c390689438258fed66254adfd6447','engine.js':'224e67909941d411e171f86153dc7220f0723246','layer_registry.json':'3e260220fd359354d931970611548d09e0afca5d','panel.js':'819a94a86e5ac89c1b0badddd2775a01306e1468','prototype.html':'f5f48f95df32ec6141dd8f455b682585a12f0a0c'}
    before={name:sha((a.pr217/name).read_bytes()) for name in pins}
    for name,want in pins.items():check('PR217 fixed Git blob '+name,blob((a.pr217/name).read_bytes())==want)
    live_bytes=a.live.read_bytes(); viewer_bytes=a.viewer.read_bytes()
    check('Current data HEAD live blob',blob(live_bytes)=='485f1aa81950e8042fb166aeb44c84a053db8f67')
    check('PR206 viewer blob',blob(viewer_bytes)=='5b81bd94c242667239239b83fd0488682dddde52')
    spec=importlib.util.spec_from_file_location('fixed_build',a.pr217/'build.py');build=importlib.util.module_from_spec(spec);spec.loader.exec_module(build)
    live=json.loads(live_bytes);h=live['history'];report=build.audit_live(live)
    check('32 raw daily array parity checks',report['array_checks']==32)
    check('schema 1',live['schema']==1)
    check('receiptSha is diagnostics hash, not a Git SHA',h['receiptSha']==h['evidence']['receipt']['files']['diagnostics.json'])
    frozen=json.loads(re.search(r'id="frozen">(.*?)</script>',(a.pr217/'prototype.html').read_text(encoding='utf8'),re.S)[1])
    check('PR217 consumes exact current history snapshot',frozen==h)
    for site,series in h['sites'].items():
        for field in ['soil','deficit','soilDaily','rain','et0','wind','direction','mslp','vpd','tmax']:
            values=series[field];check(site+' '+field+' shape/null contract',len(values)==84 and all(v is None or (type(v) in (float,int) and abs(v)<float('inf')) for v in values))
        check(site+' 13 antecedent values',len(series['soilPrior'])==13)
    for name,change in [('gzip hash',lambda x:x['history']['evidence']['receipt']['files'].__setitem__('input.json.gz','0'*64)),('raw parity',lambda x:x['history']['sites']['Tumut']['rain'].__setitem__(0,99)),('duplicate date',lambda x:x['history']['dates'].__setitem__(1,x['history']['dates'][0])),('canonical coordinates',lambda x:x['history']['sites']['Batlow'].__setitem__('coords',[0,0]))]:
        bad=copy.deepcopy(live);change(bad)
        try:build.audit_live(bad)
        except ValueError:check('build validator refuses '+name,True)
        else:check('build validator refuses '+name,False)
    for name in pins:check('Upstream unchanged '+name,sha((a.pr217/name).read_bytes())==before[name])
    check('Live/viewer bytes unchanged',a.live.read_bytes()==live_bytes and a.viewer.read_bytes()==viewer_bytes)
    out={'status':'PASS','started_utc':start.isoformat(),'elapsed_seconds':time.perf_counter()-clock,'CPU_seconds':time.process_time()-cpu,'checks':checks,'check_count':len(checks),'raw_daily_audit':report,'live_sha256':sha(live_bytes),'viewer_sha256':sha(viewer_bytes),'source_hashes':before,'checked_age_hours_at_audit':(start-dt.datetime.fromisoformat(live['checkedAt'])).total_seconds()/3600,'weather':{k:live.get(k) for k in ['archiveStatus','weatherStatus','p1Review']},'weather_valid_at':live.get('weather',{}).get('validAt'),'limits':['Daily array parity only; rolling soil/deficit diagnosis not recomputed.','No live Site content equality established.','No independent observations acquired; scientific validation unchanged.']}
    a.receipt.parent.mkdir(parents=True,exist_ok=True);a.receipt.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'status':out['status'],'checks':len(checks),'raw_array_checks':report['array_checks'],'checked_age_hours':out['checked_age_hours_at_audit']}))
if __name__=='__main__':main()
