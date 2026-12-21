"""Compile one offline derivative of fixed PR217; preserve upstream bytes.
python build.py --pr217 DIR --previous FILE --current FILE
"""
import argparse,datetime as dt,hashlib,json,re,difflib
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ['pr217','previous','current']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();pins=json.loads((HERE/'input_pins.json').read_text(encoding='utf8'));before={};assets={}
 for item in pins['files']:
  b=(a.pr217/item['path']).read_bytes();assert blob(b)==item['blob'],item['path'];assets[item['path']]=b.decode('utf8');before[item['path']]=sha(b)
 packets=[]
 for s in pins['snapshots']:
  b=getattr(a,s['id']).read_bytes();assert blob(b)==s['blob'],s['id'];packets.append({**s,'sha256':sha(b),'text':b.decode('utf8')})
 page=assets['prototype.html'];base=page
 for file in ['engine.js','panel.js']:base=base.replace('\n<script>\n'+assets[file]+'\n</script>','')
 base=base.replace(assets['panel.html']+'\n','');base=base.replace('<style>'+assets['panel.css']+'</style>','')
 base=re.sub(r'<script type="application/json" id="rx-(registry|evidence)">.*?</script>','',base,flags=re.S)
 base,n=re.subn(r'<script type="application/json" id="frozen">.*?</script>','<script type="application/json" id="frozen">__SAFE_FROZEN__</script>',base,flags=re.S);assert n==1
 base=base.replace('<a href="#explorer">关系探索</a>','<a href="#enso">历史背景</a>')
 assert 'RelationshipExplorer' not in base and 'id="explorer"' not in base and 'await fetch(' not in base
 panel=assets['panel.js'].replace('let attempts=0, current=null;','let attempts=Math.max(0,(window.initialView.attempts||1)-1), current=null, activeQuery=null;')
 panel=panel.replace('current=E.explore(data,layer,read());','activeQuery=read();current=E.explore(data,layer,activeQuery);')
 panel=panel.replace('set(E.DEFAULTS);catalogue();run();','set({...E.DEFAULTS,...window.initialView.query});catalogue();run();')
 panel=panel.replace('getAttempts:()=>attempts,registry,catalog','getAttempts:()=>attempts,getQuery:()=>activeQuery,registry,catalog')
 panel=panel.replace('return q;}','q.track=window.initialView.query?.track||\'exploration\';return q;}')
 panel=panel.replace("document.getElementById('freshness').textContent=`离线固定版 · ERA5 截至 ${data.cutoff} UTC · 查询窗 ${data.dates.length} 日 · 本页不连接数据源`;",'// Snapshot label is written once by the transaction bridge.')
 defaults={'response':'soilDaily','lag':7,'temperature':20,'tolerance':2,'elevationMin':0,'elevationMax':2000,'elevationKind':'api_returned','rainfallMin':0,'rainfallMax':1,'season':'SON','grouping':'elevation','site':'all','track':'exploration'}
 registry=json.loads(assets['layer_registry.json']);catalog=json.loads(assets['evidence_catalog.json'])
 replay_time=(dt.datetime.fromisoformat(json.loads(next(x for x in packets if x['id']=='current')['text'])['checkedAt'])+dt.timedelta(hours=1)).isoformat()
 bundle={'manifest':{'snapshots':[{k:v for k,v in x.items() if k!='text'} for x in packets],'layer':registry['layers'][0],'defaultQuery':defaults,'replayTimeUTC':replay_time,'pr217':pins['pr217'],'pr218':pins['pr218']},'packets':packets,'baseTemplate':base,'panelHtml':assets['panel.html'],'panelCss':assets['panel.css'],'panelJs':panel,'engineJs':assets['engine.js'],'registry':registry,'catalog':catalog}
 encoded=json.dumps(bundle,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
 host=(HERE/'host.html').read_text(encoding='utf8');host=host.replace('__BUNDLE__',encoded)
 for file in ['contract.js','controller.js','adapter.js']:host=host.replace('__'+file.upper().replace('.','_')+'__',(HERE/file).read_text(encoding='utf8').replace('</script','<\\/script'))
 (HERE/'index.html').write_text(host,encoding='utf8',newline='\n')
 (HERE/'evidence/source.diff').write_text(''.join(difflib.unified_diff(assets['panel.js'].splitlines(True),panel.splitlines(True),fromfile='PR217/panel.js',tofile='derived/panel.js'))+''.join(difflib.unified_diff(page.splitlines(True),base.splitlines(True),fromfile='PR217/prototype.html',tofile='derived/baseTemplate.html')),encoding='utf8')
 assert all(sha((a.pr217/name).read_bytes())==digest for name,digest in before.items())
 out={'status':'PASS','built_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'baseline_sha256_before':before,'baseline_sha256_after':before,'upstream_unchanged':True,'input_pins':pins,'snapshot_sha256':[{k:v for k,v in x.items() if k!='text'} for x in packets],'index_sha256':sha((HERE/'index.html').read_bytes()),'index_bytes':(HERE/'index.html').stat().st_size,'default_relationshipExplorerEnabled':False,'source_diff':'source.diff','scope':'Derived offline artifact only; production source and fixed PRs unchanged.'}
 (HERE/'evidence/build.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'status':'PASS','bytes':out['index_bytes'],'upstream_unchanged':True}))
if __name__=='__main__':main()
