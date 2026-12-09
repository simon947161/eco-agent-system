# 客户、竞品与知识产权初筛

**公开资料研究，2026-12-09；未访谈、未联系供应商、未验证销量/支付意愿。**

## 客户假设与反证

|候选用户|可能的任务|可能不购买的原因|后续可证伪条件（另批）|
|---|---|---|---|
|家庭花园|看到趋势、避免忘记浇水|已有低价探头；不愿付校准/维护费|若只需趋势/提醒，停止Field推销，选择Lite/成品适配|
|小农场/苗圃|不同灌溉区水分与记录|覆盖、土壤差异、安装劳动成本|不能在规定维护时间内取得稳定/可解释读数则停止|
|果园|分深度查看灌溉响应/人工复核|根区异质性、滴头影响、高误判代价|留出校准或误判门槛失败，禁止给数值水量|
|林业/保护地|低维护的长期点位监测|冠层遮光、无线遮挡、冬季低温、访问困难|冬季功耗/维护不满足则取消4W统一配置，不称适合所有林地|

建议先验证一个具明确灌溉分区的果园/苗圃案例，再决定产品化。拟议后续发现阶段10–15个独立潜在用户，记录现有替代方案、总拥有成本、实际维护行为和预先定义支付阈值；本轮样本数为0。市场规模、收入、节水百分比均不估造。

## 可比范围与公开价格

均为页面显示的USD，除另说明外税/运费/地区配置未核实，不是澳洲到手报价。

|产品|本轮看到的价格/订阅|功能和准确度边界|对BOX假设的挑战|
|---|---|---|---|
|[Ecowitt WH51](https://shop.ecowitt.com/products/wh51)|单支USD17.99，当前显示CN/NA915；Oceania433另选；网关另购；页面称app/server免费|水分趋势、IP66；本次未取得绝对VWC可溯源精度；非独立使用|低价趋势监测已存在，Lite不能仅靠“无线+AI”溢价|
|[SenseCAP S2105](https://www.seeedstudio.com/SenseCAP-S2105-LoRaWAN-Soil-Temperature-Moisture-and-EC-Sensor-p-5358.html)|当前解析页未返回售价；[活动页](https://www.seeedstudio.com/sensecap-anniversary-week.html)索引USD179仅历史参考；网关/服务费用待确认|VWC/T/EC、LoRaWAN、IP66；厂家分段精度，未独立验证|成品适配可能比定制更早达到有用功能|
|[METER TEROS12](https://metergroup.com/products/teros-12/)|本轮无确认价格；记录器/服务另行核实|专业VWC/T/bulkEC，土壤专用校准更严格；不是整机|“便宜探头等于科研仪器”缺乏证据|
|[Davis EnviroMonitor](https://www.davisinstruments.com/pages/enviromonitor)|蜂窝网关1095，IP网关495；探头/节点/激活另计；[服务页](https://www.davisinstruments.com/pages/annual-service-plans-1)蜂窝240–480/年、IP120–216/年，地区/频率不同|多节点/多变量及农业工作流；整套价格不可与单个BOX节点直接比|用户买的是维护/支持/可靠性，不只是PCB|
|BOX Field（假设）|299–499节点目标；本报告偏向399–499直销；网关/校准/安装另计|校准、离线可解释、可维护/导出为目标；当前无硬件精度结果|只有验证实际需求和总拥有成本后才能定位|

Davis主页的旧订阅示例与专门年费页不同，采用后者作为范围并标注国家资格未核实；不能混用最低区域费用。SenseCAP“最长十年电池”依工况，不作为BOX寿命承诺。竞品材料是商业自述，未做拆机、可靠性或独立对比测试。

## 初步专利筛查

查询语句：`CropX irrigation soil moisture`、`soil moisture solar wireless irrigation sensor water balance`（Google Patents，2026-12-09）。这是定向初筛，不覆盖中文/同义词/全部国家及法律状态。

|公开文献|相关性|需进一步核查|
|---|---|---|
|[US11674944B2](https://patents.google.com/patent/US11674944B2/en)|埋地无线水分传感及供电/太阳能结构|具体权利要求、申请族/AU/CN对应、有效性、硬件结构区别|
|[US7216659B2](https://patents.google.com/patent/US7216659B2/en)|低功耗环境监测/灌溉控制的长期先例|Google状态标记不能代替官方登记；相关续案/国家权利|
|[US20160157446A1](https://patents.google.com/patent/US20160157446A1/en)|CropX土壤/地形分区和传感器外推的灌溉界面|申请页“Abandoned”不清除整个专利族；算法/界面需claims对照|

**结论仅为“存在相关公开技术，原创性和实施自由均未证明”。** 通用水量平衡、无线节点、太阳能并非自动新颖；不复制探针结构、PCB、固件或竞品界面。未来保护对象可讨论校准/维护证据流程、可恢复数据合同和自主设计，但可专利性须专业复核。

## 商标与开源边界

以 `"ClimateOS" trademark` 和 `"EcoEngine" trademark Australia` 检索时，出现了具体的同名记录：[加拿大CIPO CLIMATEOS申请2150902](https://ised-isde.canada.ca/cipo/trademark-search/2150902)，申请人为ClimateView AB，涉及第42类气候/地理数据软件服务。官方搜索返回显示注册号TMA1259329、注册日2024-09-30及国际注册号1629419；详情页直接打开失败，因此当前法律状态仍需登记机关实时核验。[2024-07-10官方商标公报第1083页](https://www.ic.gc.ca/opic-cipo/tmj/eng/10Jul2024_en.pdf?edition=07-10&year=2024)的检索摘要也提供同名申请线索，但PDF直接访问同样失败；两者属于同一证据家族。这是实质品牌风险，不能仅记为“没查到”。

[ATMS](https://search.ipaustralia.gov.au/trademarks/search) 返回动态模板/错误，未取得可靠澳洲商标结果集；EcoEngine查询没有形成足够的可核查结果，不代表可用。**ClimateOS Box/BOX-001/其他名称均为NOT_CLEARED**。建议未来商业品牌先完成澳洲/中国/目标出口国的同名/近似与申请族核查，必要时选择不同名称；本轮不改现有项目名称，也不作侵权或FTO结论。初步类目9、42、44仅为待审映射。[分类入口](https://tmgns.search.ipaustralia.gov.au/)

仓库MIT许可不覆盖制造商文档、专利、商标、数据许可或芯片SDK的全部依赖。产品前需SBOM、第三方许可证、固件分发义务、商标使用和硬件设计权属检查。GEGG的商标/公司结构不在本包确认。
