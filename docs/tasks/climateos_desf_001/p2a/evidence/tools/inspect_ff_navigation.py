"""Read public regional dashboards through their published region selector.

Anonymous region/CSRF cookies are ephemeral; no account, login or observation export.
"""
import http.cookiejar, urllib.request, urllib.parse, re, json, hashlib, sys
from pathlib import Path
from datetime import datetime, timezone

root=Path(__file__).parent/'inspection_cache'
receipts=[]
for region in (sys.argv[1:] or ['riverina','murray','southeast','victoria']):
    opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def read(url, data=None, headers=None):
        with opener.open(urllib.request.Request(url, data=data, headers=headers or {}),timeout=25) as r:
            raw=r.read(524289)
            rec={'url':url,'status':r.status,'bytes_read':len(raw),'retrieved_utc':datetime.now(timezone.utc).isoformat(),'region':region,'method':'POST preference only' if data else 'GET','observations_requested':False}
            receipts.append(rec)
            if len(raw)>524288: raise ValueError('512 KiB cap')
            rec['sha256']=hashlib.sha256(raw).hexdigest()
            return raw.decode('utf-8')
    try:
        html=read('https://farmingforecaster.com.au/RegionSelector')
        token=re.search(r'name="__RequestVerificationToken"[^>]*value="([^"]+)"',html).group(1)
        read('https://farmingforecaster.com.au/RegionSelector?handler=SetRegionCookie',urllib.parse.urlencode({'Region':region}).encode(),{'RequestVerificationToken':token})
        html=read('https://farmingforecaster.com.au/Dashboard')
        (root/('ff_'+region+'.txt')).write_text(html,encoding='utf-8')
        lines=[line.strip()[:2200] for line in html.splitlines() if re.search(r'location|latitude|longitude|\.js|option|marker|siteId|station',line,re.I) and '<path' not in line]
        choices=re.findall(r'<option[^>]*value="([^"]+)"[^>]*>([^<]+)</option>',html)
        print(region, json.dumps(choices))
        samples={'riverina':['adelong','nthwagga','kyeamba'],'murray':['murray-kyeamba','murray-culcairn'],'southeast':['bookham'],'victoria':[]}
        for station in samples[region]:
            sample=read('https://farmingforecaster.com.au/Dashboard?handler=SoilMoisture&&id='+station)
            receipts[-1]['current_display_sample']=True
            (root/('ff_probe_'+station+'.txt')).write_text(sample,encoding='utf-8')
            text=re.sub(r'<script[\s\S]*?</script>', '',sample,flags=re.I)
            text=re.sub(r'<style[\s\S]*?</style>', '',text,flags=re.I)
            text=re.sub(r'<[^>]+>', ' ',text)
            print(station, re.sub(r'\s+', ' ',text)[:2200], re.findall(r'href="([^"]+)"',sample))
            detail=read('https://farmingforecaster.com.au/Probe')
            (root/('ff_detail_'+station+'.txt')).write_text(detail,encoding='utf-8')
            print('DETAIL',station,[line.strip()[:1200] for line in detail.splitlines() if re.search(r'latitude|longitude|lat:|lng:|LatLng|soil type|calibra|location|depth|<h[12345]',line,re.I)][:30])
        network=read('https://farmingforecaster.com.au/ProbeNetwork')
        (root/('ff_map_'+region+'.txt')).write_text(network,encoding='utf-8')
        print('MAP',region,[line.strip()[:1500] for line in network.splitlines() if re.search(r'latitude|longitude|LatLng|lat:|lng:|url:',line,re.I)][:15])
    except Exception as e:
        print(region,str(e))
(root/('ff_navigation_'+('details' if sys.argv[1:] else 'full')+'.receipt.json')).write_text(json.dumps(receipts,indent=2)+'\n',encoding='utf-8')
