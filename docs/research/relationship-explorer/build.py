"""Extend the fixed PR203 map with a bounded offline panel. Never acquire data."""
import argparse, base64, datetime as dt, gzip, hashlib, json, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
MAP_REF='c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8'  # same map blob as PR203
DAILY_REF='a9cd38c97281825b61ddd0b25a74dc2fbdeab787'
SITES={'Dinner Plain':[-37.023,147.241],'Batlow':[-35.5199,148.1472],
       'Tumut':[-35.3002,148.2251],'Wagga Wagga':[-35.1082,147.3598]}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def pinned(b,path,ref):
    manifest=json.loads((HERE/'evidence/source_inputs.json').read_text(encoding='utf8'))
    row=next(x for x in manifest if x['path']==path and x['ref']==ref)
    need(sha(b)==row['sha256'],'INPUT_SHA256: '+path)
    need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob'],'GIT_BLOB: '+path)
    return row
def audit_live(live):
    h=live['history'];e=h['evidence'];receipt=e['receipt']
    compressed=base64.b64decode(e['inputGzipBase64'],validate=True)
    need(sha(compressed)==receipt['files']['input.json.gz'],'INPUT_GZIP_HASH')
    raw=json.loads(gzip.decompress(compressed))
    need(raw['model']=='era5' and raw['timezone']=='GMT','SOURCE_MODEL_OR_TIME')
    need(set(h['sites'])==set(raw['sites'])==set(SITES),'SITE_IDENTITY')
    dates=h['dates'];need(len(dates)==84 and len(set(dates))==84,'DISPLAY_CALENDAR')
    need(all((dt.date.fromisoformat(b)-dt.date.fromisoformat(a)).days==1 for a,b in zip(dates,dates[1:])),'CALENDAR_GAP')
    need(dates[-1]==h['cutoff']==receipt['cutoff_utc'],'CUTOFF')
    mapping={'rain':('precipitation_sum',1,'mm'),'et0':('et0_fao_evapotranspiration',1,'mm'),
        'soilDaily':('soil_moisture_0_to_100cm_mean',1000,'m³/m³'),
        'tmax':('temperature_2m_max',1,'°C'),'vpd':('vapour_pressure_deficit_max',1,'kPa'),
        'wind':('wind_speed_10m_mean',1,'km/h'),'mslp':('pressure_msl_mean',1,'hPa'),
        'direction':('wind_direction_10m_dominant',1,'°')}
    out={'status':'PASS','source_type':'reanalysis','coverage':[dates[0],dates[-1]],'display_days':84,
        'retrieved_at':receipt['retrieved_utc'],'checked_at':live['checkedAt'],'input_gzip_sha256':sha(compressed),
        'diagnostic_rolling_fields':'Not recomputed; inherited map view. Analysis uses raw-parity daily arrays only.',
        'historical_enso_panel':'Collapsed to a fixed historical-source link; no current ENSO claim',
        'sites':{},'array_checks':0}
    for name,s in h['sites'].items():
        need(s['coords']==SITES[name],'CANONICAL_COORDINATES')
        entry=raw['sites'][name];payload=entry['payload'].encode('utf8')
        need(sha(payload)==entry['raw_sha256']==receipt['sites'][name]['raw_sha256'],'RAW_HASH')
        source=json.loads(payload);days=source['daily']['time']
        need(len(days)==len(set(days)),'DUPLICATE_SOURCE_DATE')
        need(s['grid']==receipt['sites'][name]['grid'],'GRID_LINEAGE')
        indices=[days.index(d) for d in dates];missing={}
        for target,(key,factor,unit) in mapping.items():
            need(source['daily_units'][key]==unit,'UNIT: '+key)
            arr=source['daily'][key];need(len(arr)==len(days),'SOURCE_SHAPE')
            expected=[None if arr[i] is None else arr[i]*factor for i in indices]
            actual=s[target];need(len(actual)==84,'VIEW_SHAPE')
            need(all((a is None and b is None) or (isinstance(a,(int,float)) and isinstance(b,(int,float)) and abs(a-b)<=1e-9) for a,b in zip(actual,expected)),'RAW_VIEW_PARITY: '+target)
            missing[target]=[d for d,v in zip(dates,actual) if v is None];out['array_checks']+=1
        out['sites'][name]={'raw_sha256':sha(payload),'source_request':entry['request'],
            'source_calendar':[days[0],days[-1]],'source_rows':len(days),'missing_display':missing,
            'requested_coordinates':s['coords'],'returned_grid':s['grid']}
    return out
def json_tag(id,obj):
    text=json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c')
    return f'<script type="application/json" id="{id}">{text}</script>'
def build(map_path,live_path):
    original=map_path.read_bytes();live_bytes=live_path.read_bytes()
    map_pin=pinned(original,'docs/research/four-site-drought/ClimateOS_Four_Site_Water_Map.html',MAP_REF)
    live_pin=pinned(live_bytes,'live.json',DAILY_REF)
    live=json.loads(live_bytes);report=audit_live(live)
    page=original.decode('utf8')
    page,n=re.subn(r'<script type="application/json" id="frozen">.*?</script>',lambda m:json_tag('frozen',live['history']),page,flags=re.S);need(n==1,'FROZEN_SLOT')
    # Preserve all upstream bytes on disk. Derived view alone is forced offline even on localhost.
    page,n=re.subn(r'async function checkLatest\(\)\{.*?\n\}',"async function checkLatest(){ return; /* #216 fixed offline view */ }",page,flags=re.S);need(n==1,'NETWORK_FUNCTION_SLOT')
    page=page.replace("$('#check-live').hidden=location.protocol==='file:';","$('#check-live').hidden=true;")
    page,n=re.subn(r'<section id="enso".*?</section>',f'<section id="enso" class="details-section"><h2>气候驱动：历史背景</h2><p>原地图的海洋通报属于 2026 年 11–12 月历史背景。本轮未重新核验其数值，不把它接入局地因果或预测。见 <a href="https://github.com/simon947161/eco-agent-system/blob/{MAP_REF}/docs/research/four-site-drought/ClimateOS_Four_Site_Water_Map.html">原固定来源</a>及下方 climate-drivers 证据索引。</p></section>',page,flags=re.S);need(n==1,'ENSO_SLOT')
    # Existing updateDates uses these anchors; retain them inside a hidden wrapper.
    page=page.replace('<h2>气候驱动：历史背景</h2>','<h2>气候驱动：历史背景</h2><div hidden><span id="enso-coverage"></span><span id="enso-local"></span></div>')
    page=page.replace('<title>ClimateOS · 四地水分地图</title>','<title>ClimateOS · 四地地图与关系探索 · 离线</title>')
    page=page.replace('<a href="#enso">厄尔尼诺</a>','<a href="#explorer">关系探索</a>')
    page=page.replace('<section id="enso"', (HERE/'panel.html').read_text(encoding='utf8')+'\n<section id="enso"',1)
    page=page.replace('</head>','<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\'; style-src \'unsafe-inline\'; img-src data:; connect-src \'none\'; form-action \'none\'; base-uri \'none\'">\n<style>'+(HERE/'panel.css').read_text(encoding='utf8')+'</style>\n</head>')
    registry=json.loads((HERE/'layer_registry.json').read_text(encoding='utf8'));catalog=json.loads((HERE/'evidence_catalog.json').read_text(encoding='utf8'))
    scripts=json_tag('rx-registry',registry)+json_tag('rx-evidence',catalog)
    for file in ['engine.js','panel.js']: scripts+='\n<script>\n'+(HERE/file).read_text(encoding='utf8')+'\n</script>'
    page=page.replace('</body>',scripts+'\n</body>')
    need('await fetch(' not in page,'NETWORK_CODE_REMAINS')
    out=HERE/'prototype.html';out.write_text(page,encoding='utf8',newline='\n')
    report.update({'map_input':map_pin,'daily_input':live_pin,'compiled_sha256':sha(out.read_bytes()),
        'source_files_unchanged':map_path.read_bytes()==original and live_path.read_bytes()==live_bytes})
    (HERE/'evidence/input_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'status':'PASS','array_checks':report['array_checks'],'output_bytes':out.stat().st_size,'compiled_sha256':report['compiled_sha256']}))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--map',type=Path,required=True);p.add_argument('--live',type=Path,required=True)
    a=p.parse_args();build(a.map,a.live)
