"""R0 + dated reading addendum. Separate candidate gates from map arcs."""
import csv,json
from models import ROOT,read,digest
write=lambda name,obj:(ROOT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
data=read('../globe/data.json')
sources=data['sources']
access={'jp':55,'de':65,'es':56,'id':64,'ng':68,'in':63,'us':80,'uk':71}
for s,n in zip(sources,data['nodes']):
    k=n['id']
    assert s['id']==n['evidence_id']
    s['r0_read_status']=s['read_status']
    if k in access:
        s.update(read_status='DIRECT_BODY_READ',author_body=s['author_body'] or s['author_metadata'],
                 canonical_verification='R1 exact article URL and byline via rendered text, HTML canonical tag unverified',
                 r1_access_date_utc='2026-12-16',r1_byline_line=access[k],r1_metadata_line=40)
        n.update(status='SECONDARY_REPORTED',source_read='DIRECT',source_status=s['read_status'],author_body=s['author_body'])
    if k in ('fr','br'):s['r1_recheck']='BLOCKED on retry, retain R0 direct snapshot only'
write('SOURCE_INDEX_R1.json',sources)
# Explicit source locators for qualitative claim extensions. All are report context.
pairs={
'au':('T1 chilled-water optimisation','NEM growth forecast','au-03 / au-02'),
'br':('lightweight rain prediction and forest monitoring','cooling and drought exposure','R0 br-04 / br-03, fire demand not located'),
'ca':('weather emulation','proposed data-centre expansion','ca-01 / ca-02'),
'cn':('dispatch research','possible curtailment','R0 summary / cn-01, unverified'),
'eu':('regional reporting','low heat reuse','eu-05 / eu-04, regional context only'),
'fr':('generation mix context, no transferable power demonstrated','annual data-centre load range only','fr-04 / fr-01..02, no hourly trace'),
'de':('home heat-pump controller simulation','Frankfurt grid queue for large new facilities','L48 / L52'),
'in':('satellite-supported irrigation, flood tools','cooling and coal dependence','L45–46 / L48–49'),
'id':('BMKG radar and satellite 3 h rain nowcast feasibility, peat fire work','limited evidence of local AI building efficiency','L46, L49 / L50'),
'jp':('Tokyo occupied HVAC controls','rising digital load, heat-pump housing need not shown','L48–49 / L52'),
'ng':('farm advisories','flood risk across >30000 communities, observation gaps','L61 / L46–48'),
'sa':('dust and heat forecasting','freshwater scarcity, brine and cooling exposure','L44 / L46'),
'za':('Aerobotics tree water-stress sensing','Western Cape fruit-sector irrigation and tree stress','L46 / L46, need for a seasonal service not quantified'),
'es':('Valencia drought outlook up to six months','Valencia water scarcity and Aragón electricity competition','L48 / L48 and L52'),
'uk':('London flexible compute','digital energy burden, no site-level missing supply contract','L47 / L57, uk-01..03'),
'us':('wildfire detection','small commercial building automation gap','L42 / L56')}
register=[]
for s,n in zip(sources,data['nodes']):
    k=n['id']
    supply,demand,locator=pairs[k]
    for role,claim in [('supply',supply),('demand',demand)]:
        register.append(dict(id=k+'-'+role,source_id=s['id'],role=role,summary=claim,scope=n['en'],
                             source_locator_supply_then_demand=locator,report_date=s['date'],measurement_period=None,
                             grade='SECONDARY_CONTEXT',url=s['url'],R0_related_claims=n['claim_ids']))
for r in register:
    r['additional_context']=read('demand_checks.json').get(r['id']) if r['role']=='demand' else None
write('roles.json',register)
edges=[]
def candidate(a,b,theme,geo,en,zh,units,design,test_zh,block,block_zh,gate='PASS'):
    e=dict(id='r1-'+a+'-'+b,a=a,b=b,from_id=a,to_id=b,theme=theme,
           geo=geo,period='2026-12-13 report snapshot, proposed local paired trials. Historical overlap unknown.',
           supply_claim_id=a+'-supply',demand_claim_id=b+'-demand',evidence_ids=['csc-'+a,'csc-'+b],
           grade='SECONDARY_CONTEXT',en=en,zh=zh,variables=units,validation_method=design,validation_zh=test_zh,
           conditions=block,conditions_zh=block_zh,mechanism_gate=gate,local_data_rights_gate='UNKNOWN',
           status='HYPOTHESIS' if gate=='PASS' else 'NOT_IDENTIFIABLE',cooperation_evidence=None)
    e['context_id']=read('demand_checks.json').get(b+'-demand',{}).get('source')
    edges.append(e)
candidate('uk','de','energy','London → Frankfurt','Test deferral against connection limits','延后任务能否缓解接网瓶颈','kW · kWh · kgCO₂e','Replay constraint windows at fixed deadlines','按接网限制时段回放同一批任务','A queue need not be peak-driven. Require grid traces and SLA rights.','排队原因可能与峰值无关，需电网时序和服务协议许可')
candidate('uk','es','energy','London → Aragón','Test load timing under competition for grid space','算力错峰与工业负荷竞争','kW · h','Compare coincident peaks and rebound under equal jobs','固定任务数检验同时峰值和反弹','Planned sites may not operate. Need local feeder and contract data.','规划项目可能未投运，需本地馈线数据及合同许可')
candidate('jp','id','build','Tokyo → Indonesia','Test HVAC controls in humid buildings','在湿热建筑测试空调控制','kWh/m² · K·h · %RH','Match zones, occupancy, ventilation and humidity','配对分区、占用、通风和湿度','Local metering and rights required. Latent load may erase savings.','需本地计量和授权，除湿负荷可能抵消节电')
candidate('jp','de','build','Tokyo → Germany','Test occupied controls under high building demand','高建筑能耗下测试占用控制','kWh/m² · K·h','Separate commercial and residential cohorts','商用和住宅分组验证','Housing heat pumps differ from office HVAC. Need matched stock.','住宅热泵与办公空调有别，需同类样本','UNKNOWN')
candidate('de','jp','build','Germany → Tokyo','Simulated heat pumps to offices','住宅热泵模拟迁入办公室','kWh/m²','Compare matched heat-pump homes first','先比较同类热泵住宅','No matching housing demand evidence. Simulation versus field.','缺对应住宅需求，模拟与现场口径不一','FAIL')
candidate('za','es','nature','Cape Town → Valencia','Test orchard stress imagery under water scarcity','缺水条件下检验果树胁迫遥感','m³/ha · kg/ha','Randomise comparable orchards at fixed yield target','同种果园分组，在相同产量门槛比较用水','Need imagery rights, ground sensors and local crop overlap.','需航拍授权、地面传感器及相同作物')
candidate('es','za','nature','Valencia → Western Cape','Test seasonal drought lead for fruit irrigation','测试果园灌溉季节性干旱预报','months · m³/ha','Out-of-season hindcast versus local climatology','跨季回测，与本地气候基线对照','Opposite seasons and reservoir rules require local validation.','南北半球季节相反，需核对水库规则与数据许可')
candidate('id','ng','weather','Indonesia → Nigeria','Test short rain forecasts before flood alerts','检验短时降水对洪水预警的帮助','mm/h · min · F1','Hold out storm basins and compare false alarms','按流域留出暴雨样本，对比误报','Rain is not flood stage. Need licensed radar, gauges and routing.','降雨不能替代洪水水位，需雷达许可、水文站和汇流模型')
candidate('id','br','nature','Indonesia → Brazil','Peat-fire transfer','泥炭火险迁移','ha · F1','Stratify by fuel and satellite coverage','按燃料和卫星覆盖分层','No documented matching peat-fire gap. Ground truth unknown.','缺对应泥炭火险需求与地面真值','UNKNOWN')
candidate('fr','uk','energy','France → Great Britain','Generation share versus flexible demand','发电结构与柔性需求','kgCO₂e/kWh','Require hourly marginal and interconnector evidence','需分时边际因子与跨区互联证据','National mix cannot supply a specific shift.','全国电源结构无法证明具体时段的供电','FAIL')
candidate('uk','fr','energy','London → France','Test load flexibility','测试负荷柔性','kW','Match on local congestion hours','按当地拥塞时段配对','Annual load alone does not show a local congestion window.','年用电量无法识别当地拥塞时段','UNKNOWN')
candidate('ng','in','nature','Nigeria → India','Low-compute farm advice','低算力农情建议','Wh · F1','Test field accuracy per device','比较端侧农情精度','No common energy or crop ground truth.','缺共用能耗与作物真值','UNKNOWN')
candidate('in','ng','weather','India → Nigeria','Test flood-warning methods against local events','对当地洪水事件测试预警方法','min · F1','Compare lead and false alarms by basin and season','分流域和季节检验预警提前量及误报','Need local terrain, gauges, rights and offline delivery. Low compute unproven.','需地形、测站、许可和离线传递条件，低算力未证实')
write('NON_AU_SUPPLY_DEMAND.json',edges)
with (ROOT/'NON_AU_SUPPLY_DEMAND.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=edges[0]);w.writeheader()
    for e in edges:w.writerow({**e,'evidence_ids':'|'.join(e['evidence_ids'])})
for e in edges:
    assert e['a']!='au' and e['b']!='au' and e['a']!=e['b']
    for key in ('supply','demand'):
        assert any(r['id']==e[key+'_claim_id'] and r['role']==key and r['source_id'] in e['evidence_ids'] for r in register)
    if e['status']=='HYPOTHESIS': data['edges'].append(e)
assert len(register)==32 and len(set(x['id'] for x in edges))==len(edges)
print('16 reports, 32 roles,',len(edges),'directions,',len(data['edges'])-15,'non-AU hypotheses, 0 verified cross-border relationships')
