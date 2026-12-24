"""Check delivered v1 evidence. Optional raw cross-check via calendar grouping."""
import csv
import json
import math
import sys
from datetime import datetime, timedelta
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import admission as a


def read(name):
    with open(name,encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def validate(rows, inventory, contract):
    keys=[(r['source'],r['variable']) for r in inventory]
    a.need(len(set(keys))==len(keys),'duplicate inventory')
    a.need(contract['causal_candidate']['status']=='DESIGN_ONLY','no estimation')
    a.need(contract['version']==1 and contract['gates']['FORCING_ADMISSION']['status']=='PARTIAL','version')
    for gate in ['WATER_CLOSURE_READY','ENERGY_CLOSURE_READY','CAUSAL_INTERVENTION_READY']:
        a.need(contract['gates'][gate]['status']=='BLOCKED','prohibited use')
    m=a.manifest()
    admitted={}
    for r in inventory:
        k=r['variable']
        if k not in a.FIELDS:
            a.need(r['gate']=='BLOCKED' and r['use']=='none','unsupported variable')
            continue
        src,u,op,z,_,use=a.FIELDS[k]
        receipt=m['sources'][src]
        a.need(r['source']==src and r['sha256']==receipt['sha256'] and r['vintage']==receipt['utc']
               and r['unit']==a.unit(k) and r['native']==u and r['level']==z
               and r['operator']==op and r['use']==use and k not in admitted,'inventory')
        a.need(r['evidence']==('VERIFIED_OBSERVATION' if src=='station' else 'QUALIFIED_REANALYSIS'),'class')
        a.need(r['clock']==('label day' if src=='station' else
               ('UTC instant' if op=='mean' else 'preceding UTC hour')),'time semantics')
        a.need(r['footprint']==('070217 point' if src=='station' else 'ERA5 0.25 degree cell')
               and r['rights']==('NODD CC0' if src=='station' else 'CC BY 4.0 noncommercial API'),'rights/space')
        admitted[k]=r
    a.need(set(admitted)==set(a.FIELDS),'inventory keys')
    a.need(a.digest(Path('daily.csv').read_bytes().replace(b'\r\n',b'\n'))==
           'd960a62a552a2bc6e0f1f4f5edfb79da4ffd4c7997d7d79372185d84a5d8b69d','daily snapshot')
    expected,counts=a.summarize(a.parse(read('daily.csv')))
    a.need(len(rows)==len(expected),'count')
    for got,want in zip(rows,expected):
        a.need(got=={k:str(v) if v is not None else '' for k,v in want.items()},'record')
    for k,r in admitted.items():
        a.need(int(r['months'])==counts[k] and r['gate']==('PASS' if counts[k]==120 else 'PARTIAL'),'gate')
    for item in read('coverage.csv'):
        k=item['variable']
        sub=[r for r in expected if r['variable']==k]
        a.need(int(item['months'])==counts[k] and int(item['valid'])==sum(r['valid'] for r in sub)
               and int(item['expected'])==sum(r['expected'] for r in sub)
               and item['missing']==' '.join(r['start'][:7] for r in sub if r['status']=='UNKNOWN'),'coverage')
    a.need(json.load(open_json('support.json'))==dict(counts),'support')


def open_json(path):
    from io import StringIO
    return StringIO(Path(path).read_text(encoding='utf8'))


def raw(root,rows):
    m=a.manifest()
    rec=m['sources']['extra']
    h=json.loads(a.read_raw(root/'raw275/era.json',rec),parse_float=Decimal)['hourly']
    groups=defaultdict(list)
    for stamp_idx,stamp in enumerate(h['time']):
        d=datetime.fromisoformat(stamp)
        for k in h:
            if k=='time':
                continue
            end=k in ('shortwave_radiation','snowfall','et0_fao_evapotranspiration')
            label=d-timedelta(hours=int(end))
            if 2015<=label.year<=2024:
                groups[k,label.year,label.month].append(Decimal(h[k][stamp_idx]))
    count=0
    for r in rows:
        if r['source']!='extra':
            continue
        d=datetime.fromisoformat(r['start'])
        k=r['variable']
        v=groups[k,d.year,d.month]
        a.need(len(v)==int(r['valid'])==int(r['expected']),'support')
        x=sum(v)
        if k=='shortwave_radiation':
            x*=Decimal('0.0036')
        elif k not in ('snowfall','et0_fao_evapotranspiration'):
            x/=len(v)
        a.need(math.isclose(float(x),float(r['value']),rel_tol=1e-12,abs_tol=1e-12),'decimal check')
        count+=1
    a.need(count==1200,'field count')
    print('PASS independent Decimal hour-to-month',count)


if __name__=='__main__':
    rows=read('monthly.csv')
    validate(rows,read('inventory.csv'),json.load(open_json('contract.json')))
    print('PASS contract',len(rows))
    if len(sys.argv)>1:
        raw(Path(sys.argv[1]),rows)
