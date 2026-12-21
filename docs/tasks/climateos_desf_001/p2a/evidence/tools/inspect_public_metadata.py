"""Bounded, unauthenticated metadata inspection; never fetch observation archives."""
import hashlib, json, re, sys, urllib.request
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).parent
URLS = {
 'ff_regions': 'https://farmingforecaster.com.au/RegionSelector',
 'oznet_archive': 'https://www.oznet.org.au/mdbdata/mdbdata.html',
 'cosmoz_stations': 'https://landscapes-cosmoz-api.tern.org.au/rest/stations?count=100&offset=0',
}
out = ROOT / 'inspection_cache'
out.mkdir(exist_ok=True)
for key in sys.argv[1:] or URLS:
    url = URLS.get(key, key)
    label = key if key in URLS else hashlib.sha256(url.encode()).hexdigest()[:12]
    receipt = {'url':url, 'retrieved_utc':datetime.now(timezone.utc).isoformat(), 'limit_bytes':524288, 'timeseries_archives_requested':False, 'current_display_sample':'handler=SoilMoisture' in url}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'ClimateOS-P2A-metadata-inspection/1.0'}), timeout=25) as r:
            data = r.read(524289)
            receipt.update(status=r.status,bytes_read=len(data))
            if len(data)>524288: raise ValueError('metadata response exceeds 512 KiB cap')
            receipt.update(status=r.status, final_url=r.url, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), content_type=r.headers.get('Content-Type'))
        (out/(label+'.txt')).write_bytes(data)
        if label=='cosmoz_stations':
            parsed=json.loads(data)
            fields=['site_no','site_name','latitude','longitude','installation_date','decommission_date','status','site_description','timezone','bulk_density','lattice_water_g_g','soil_organic_matter_g_g']
            relevant=[{k:s.get(k) for k in fields} for s in parsed['stations'] if s['site_name'] in ['Temora','Tumbarumba','Yanco','Namadgi'] or 'Namadgi' in s['site_name']]
            receipt.update(total_station_records=parsed['meta']['total'], selected_stations=relevant)
        else:
            text=data.decode('utf-8',errors='replace')
            receipt['links']=re.findall(r'(?:src|href)=["\']([^"\']+)',text)[-40:]
            receipt['relevant_lines']=[s.strip()[:1000] for s in text.splitlines() if re.search(r'Riverina|South East|Bookham|Tumut|Batlow|script|select|option|\.js|fetch|ajax',s,re.I)][-45:]
    except Exception as e:
        receipt['error']=str(e)
    (out/(label+'.receipt.json')).write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in receipt.items() if k not in ['relevant_lines','links','selected_stations']},ensure_ascii=False))
