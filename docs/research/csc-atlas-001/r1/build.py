from network import data,register,write,read,ROOT
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
G=ROOT.parent/'globe'
def local(name):return (ROOT/name).read_text(encoding='utf8')
data.update(issue='https://github.com/simon947161/eco-agent-system/issues/240',roles=register,r1_access_date='2026-12-16',r1_sources=read('evidence.json'))
for c,line in zip(data['claims'],local('zh.txt').splitlines(),strict=True):
    c['metric_zh'],c['limit_zh']=line.split('｜')
    c['unit_zh']={'count':'项','ratio':'倍','degC':'°C','L/yr':'L/年','TWh/yr':'TWh/年','L/day':'L/天','tCO2/yr':'tCO₂/年','m3':'m³'}.get(c['unit'],c['unit'])
for e,note in zip(data['edges'][:15],local('compare.txt').splitlines(),strict=True):e['zh_detail']=note
for e in data['edges'][15:]:
    e['zh_detail']=' · '.join([e['variables'].replace('months','月'),e['validation_zh'],e['conditions_zh']])
    ctx=read('demand_checks.json').get(e['demand_claim_id'])
    if ctx:
        e['zh_detail']+=' '+ctx['zh']
        e['conditions']+=' '+ctx['limit']
data['stories']=[
 dict(id='uk',en='Shift 80 jobs',zh='错峰完成 80 项任务',out_en='Peak −22.8 kW · energy +4.8 kWh',out_zh='削峰 22.8 kW · 多用 4.8 kWh',limit_en='Moving recovery to cleaner hours cuts attributed emissions by 46.56 kgCO₂e. A dirtier window adds 18.96 kg instead. No measured dispatch benefit.',limit_zh='移到较清洁时段，按平均因子少计 46.56 kgCO₂e。若移到高碳时段，反多 18.96 kg。尚无实际调度收益验证。',claims='W1 · uk-01 / uk-02 / au-01 · NG / PRE / AEMO'),
 dict(id='jp',en='Control one zone',zh='调节单区供暖',out_en='40.12 → 36.65 kWh · peak rises',out_zh='40.12 → 36.65 kWh · 峰值上升',limit_en='Same modelled occupied temperature band and air volume. Morning recovery raises peak from 2.65 to 12.78 kW. No humidity or comfort validation.',limit_zh='模型中占用温度区间和通风量相同。早晨恢复供暖使峰值由 2.65 升到 12.78 kW，湿度与实际舒适性待测。',claims='W2 · jp-01 / jp-02 / au-03 · DK'),
 dict(id='sa',en='Cool 1 MWh of IT',zh='为 1 MWh 算力用电排热',out_en='Dry → wet · +1.92 m³ withdrawal',out_zh='干冷改湿冷 · 多取水 1.92 m³',limit_en='Hot case only. Saving 102 kWh increases consumption by 1.44 m³. Hybrid loop still needs water. No site calibration.',limit_zh='仅高热情景。省电 102 kWh，同时多耗水 1.44 m³。混合闭环仍需补水。未做场址校准。',claims='W3 · sa-02 / za-03 / au-01 · DOE')]
h=(G/'index.html').read_text()
a=h.index('const data=')+len('const data=')
b=json.JSONDecoder().raw_decode(h,a)[1]
# Modify the original viewer in place in memory. Never write the R0 files.
h=h[:a]+'__R1__'+h[b:]
def rep(x,y):
    global h
    assert x in h,x
    h=h.replace(x,y)
rep('</style>',"""#stories{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px;margin-top:7px}
#stories button{text-align:left;color:#88ebc3;font-size:14px}#stories small{display:block;margin-top:4px}#paths{display:flex;flex-wrap:wrap;gap:5px;margin-top:8px}#paths button{font-size:12px;padding:6px}#scope{border-color:#6ce0b5;color:#92f4d2}#network{display:block;margin-top:14px}.study{padding:14px;background:#163c37;color:#c2fce1;border-radius:12px}.study p{color:#ddf7ef;margin:6px 0}.detail{overflow-wrap:anywhere}#sourceTitle{display:block;margin-top:18px}
</style>""")
rep('<button id="spin">','<select id="scope"></select><button id="spin">')
rep('<button id="jsonExport">','<button id="snapshot"></button><button id="jsonExport">')
rep('<p class="note" id="mapnote">','<small id="network"></small><div id="paths"></div><p class="note" id="mapnote">')
rep('</header>','</header><small id="sourceTitle"></small><div id="stories"></div>')
rep('function vis(n){return ', "function vis(n){return (view!=='other'||graph().some(e=>e.a===n.id||e.b===n.id))&&")
rep('data.edges','graph()')
rep('function copy(){',local('ui.js')+'\nfunction copy(){panel();')
rep('<option value=BLOCKED>\'+t(\'Indexed / direct blocked\',\'索引文本 / 正文受阻\')+\'</option>','')
rep("esc(n.source_status)","esc(n.evidence_id)+' · '+t('Report read','已读正文')")
rep("</h2><p class=\"note\">","</h2>'+story(n)+'<p class=\"note\">")
rep('esc(c.metric)',"esc(c.id)+' · '+esc(zh?c.metric_zh:c.metric)")
rep('esc(c.unit)','esc(zh?c.unit_zh:c.unit)')
rep('esc(c.status)','esc(statusLabel(c.status))')
rep("esc(c.period)+' · '+esc(c.spatial_scope)+'<br>'+esc(c.kind)+'<br>'+esc(c.limitations)","(zh?esc(c.limit_zh):esc(c.period)+' · '+esc(c.spatial_scope)+'<br>'+esc(c.kind)+'<br>'+esc(c.limitations))")
start=h.index('es.map(e=>\'<details')
h=h[:start]+"es.map(relationship).join('')}"+h[h.index('\nfunction select',start):]
rep('>Climate Scorecard archive</a>',">Climate Scorecard · 105</a>")
rep('>Issue #240</a>',">#240</a>")
rep('__R1__',json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c'))
assert json.JSONDecoder().raw_decode(h,h.index('const data=')+len('const data='))[0]==data
assets={'index.html':h,'data.json':json.dumps(data,ensure_ascii=False,indent=1),'LICENSE.md':(G/'LICENSE.md').read_text(),
        'README.md':local('OFFLINE.md'),'SOURCES.md':(G/'SOURCES.md').read_text().replace('8 direct reports and 8 indexed source text entries.','R0 8 direct + 8 R1 supplemental direct readings. See data.json sources, r1_sources and roles. No saved article bodies.'),
        'models.md':local('RELATIONSHIP_MODELS_ZH.md'),'assumptions.json':local('assumptions.json'),'models.py':local('models.py'),'evidence.json':local('evidence.json'),'candidates.csv':local('NON_AU_SUPPLY_DEMAND.csv')}
path=ROOT/'CSC-ATLAS-001_Globe_Bilingual.zip'
with ZipFile(path,'w') as z:
    for k,v in sorted(assets.items()):
        i=ZipInfo(k,(2026,12,16,0,0,0));i.external_attr=0o100644<<16
        z.writestr(i,v.encode('utf8'),compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(path) as z:
    assert not z.testzip()
    print('R1 CRC PASS',len(z.infolist()),path.stat().st_size)
