"""Verify four existing pinned data files; emit metadata, never station values."""
import argparse, datetime as dt, hashlib, json
from pathlib import Path
PINS={'live.json':'485f1aa81950e8042fb166aeb44c84a053db8f67','silo-daily.json':'01787d546da49051c94cabeaa716874064e4f088','snowy-monaro-daily.json':'58460c0b1b3eeed18b654897b5cb94570d506da3','park-observations.json':'4f5503ed3e3de4ec7e70e0765b73bf68868b4870'}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cache',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args();rows=[];data={};checks=[]
    def check(name,ok):
        checks.append({'name':name,'pass':bool(ok)})
        if not ok:raise AssertionError(name)
    for name,expected in PINS.items():
        b=(a.cache/name).read_bytes();d=json.loads(b);data[name]=(b,d)
        git=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();check(name+' pinned Git blob',git==expected)
        rows.append({'file':name,'blob':git,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'schema':d['schema'],'checkedAt':d.get('checkedAt'),'status':d.get('status'),'latest':d.get('latest'),'common':d.get('common'),'top_level_keys':list(d),'raw_values_republished':False})
    silo=data['silo-daily.json'][1];region=data['snowy-monaro-daily.json'][1];live=data['live.json'][1];park=data['park-observations.json'][1]
    check('Regional parent hash equals exact SILO bytes',region['parentSha256']==hashlib.sha256(data['silo-daily.json'][0]).hexdigest())
    check('SILO identifies actual live-changing commit',silo['liveCommit']=='7abb4604016baee612fc99c250a16bcdd3bf1638')
    check('Canonical four live site identities',set(live['history']['sites'])=={'Dinner Plain','Batlow','Tumut','Wagga Wagga'})
    out={'status':'PASS','observed_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'head':'a9cd38c97281825b61ddd0b25a74dc2fbdeab787','files':rows,'checks':checks,'check_count':len(checks),'park_metadata':{'station_count':park['stationCount'],'series_count':park['seriesCount'],'counts':park['counts']},'limits':'Sibling raw numeric parity/rights not revalidated; not eligible for new relationship analyses. Git hashes and parent link checked only.'}
    a.receipt.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'status':'PASS','checks':len(checks),'files':len(rows)}))
if __name__=='__main__':main()
