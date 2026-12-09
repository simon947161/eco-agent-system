# 中国制造路径与合规风险

## 三条制造路径

|路径|公开证据|MOQ/时间/费用已知与未知|推荐用途|
|---|---|---|---|
|A 成品设备+ClimateOS薄适配|SenseCAP S2105等现成传感器|当前价格/服务/开放协议细节仍要确认；无定制模具|先验证数据价值和需求，减少硬件风险|
|B 中国模块+自主PCB/标准外壳|[JLCPCB费用](https://jlcpcb.com/help/article/pcb-assembly-price)、[Seeed Fusion](https://support.seeed.cc/portal/en/kb/articles/how-long-do-fusion-pcb-pcba-orders-take)、[PCBWay能力](https://www.pcbway.com/assembly-capabilities.html)|JLC经济装配setup8.18/stencil1.53只是费用组成；PCBWay页面最低5片；Seeed约7工作日OPL/20非OPL为参考，另加运输/元件缺货|本轮Field候选路线；校准和产品合规仍由责任方负责|
|C OEM/ODM定制整机|[Seeed定制服务](https://www.seeed.cc/customization)包含轻定制和完整开发|硬件MOQ/NRE、IP权属、校准、追溯均未确认；[公开轻定制2–8周](https://www.seeed.cc/post/unveiling-seeed-studios-odm-offerings-tailored-solutions-for-your-needs)不是新品交付承诺|需求/校准和成本通过后再评估，不提前开模|

未访问下单/询价流程、未上传Gerber/BOM、未发邮件/表单、未联系任何厂家。1台经济情景只是研究样机单价等值；若PCBA最低5片，应按实际批量重新预算，不承诺能订1片。

单一供应方风险：探头、无线模块、外壳电池分别保留第二来源类别，但替代不得默默变更测量模型。至少为传感器、晶振/RF、充电保护、密封件建立变更通知和重新验证规则；本轮没有合格供应商名单或审厂证据。

## BOM之外的制造工作

- 原型：标准UV稳定聚碳酸酯外壳候选、可换线缆/电池/探头、IP目标需整机测试；探头IP68不等于盒子IP68。透气膜、滴水环、凝露、昆虫、盐雾/紫外、连接器腐蚀和应力释放须验证。
- PCB：接口保护、射频布局/天线净空、充电散热、采样电源切断、测试点、编程序列和失效可追踪设计。生产方案可以用标准SMT；PCB本身便宜不代表仪器精度便宜。
- 电源：单节LiFePO4配兼容充电器（例如[S07](https://www.ti.com/product/BQ25185)），不可使用默认4.2V锂离子充电终止。需要独立电池保护、NTC低温禁充、太阳能开路电压/冷温升高校核、短路/过流/欠压、传感器升压效率和热测试。电芯/保护板/太阳能组件型号尚未冻结。
- 校准：批号→器件序号→参考仪器证书→原始校准点→系数/算法版本→出厂检查。工作量及失效返工纳入单位费用；土壤专用校准和现场安装另列，不能用空气/水两点校验替代。
- QA：来料抽检、首件、AOI/Xray适用项、电源/通讯/电流功能、断电写入、温湿循环、密封、探头比对及包装运输。PCBWay的99.5%营销通过率不采用为BOX良率；计算采用90/94/97/98%的未验证情景。
- 追溯：固件/硬件版本、器件替代、测试工位、测试仪器到期、失败/返工/放行责任；预留批次隔离与召回清单。首批良率/退货率决定是否停止扩量。
- NRE基准假设USD50k=设计/DFT15k+校准夹具10k+合规测试25k；区间30k–100k仅预算敏感性，非报价。标准外壳不含专用注塑模具；若开模，另估10k–30k假设并重新审查，不能摊入不存在的销量。

## 合规准入清单（没有任何认证结论）

|领域|本轮官方资料|产品前必须补齐|
|---|---|---|
|澳洲RCM/射频/EMC|[ACMA五步](https://www.acma.gov.au/5-steps-suppliers)：适用规则、测试证明、记录、责任供应方、标签|最终整机配置/天线/固件对应的测试、技术档案和责任方；模块认证不自动覆盖整机|
|AU915|[LIPD2025正式文本](https://www.legislation.gov.au/F2025L01047/asmade/2025-09-05/text/original/epub/OEBPS/document_1/document_1.html)Table8列915–928MHz数字调制1W EIRP且cl43限制峰值PSD25mW/3kHz；跳频另有条件|确定实际调制/带宽/信道/天线增益和适用类别；没有“915MHz全球通用”或“一律可发1W”的结论|
|电气/电池|[EESS](https://www.eess.gov.au/Equipment/)区分超低压与in-scope设备；[IATA2026](https://www.iata.org/contentassets/05e6d8742b0047259bf3a700bc9d42b9/lithium-battery-guidance-document.pdf)要求相关锂电池运输证据|最终电池包UN38.3摘要、保护、包装/标签/运输模式和承运规则；外接市电适配器单独分类；低压不等于无安全义务|
|隐私|[OAIC APP概念](https://www.oaic.gov.au/privacy/australian-privacy-principles/australian-privacy-principles-guidelines/chapter-b-key-concepts)|适用主体/跨境处理、位置与账户关联、同意/撤回/导出/删除、泄露响应和保留期限；不假定小企业全面豁免|
|税/进口|[ATO GST](https://www.ato.gov.au/businesses-and-organisations/gst-excise-and-indirect-taxes/gst/how-gst-works)|HS归类、原产地/协定资格、关税和进口GST抵扣条件；本包5%关税/可抵扣仅情景|
|EU候选出口|[RED官方入口](https://single-market-economy.ec.europa.eu/sectors/electrical-and-electronic-engineering-industries-eei/radio-equipment-directive-red_en)|RED/CE、EMC/安全、RoHS/WEEE、电池及隐私适用性由合规专业人员确认；当前网络安全过渡要求须按上市日重查|
|US候选出口|FCC资料访问失败，保留[入口](https://www.fcc.gov/engineering-technology/laboratory-division/general/equipment-authorization)|设备授权/发射与非故意辐射/标识和模块整合条件未核验，出口HOLD|
|中国制造/内销|本轮只研究公开制造服务|制造合同、质量/IP/出口文件待核；若中国销售还需当地无线/产品/数据规则专项调查，不能沿用澳洲许可|

网络：Wi-Fi需现有覆盖；LoRaWAN需网关和本地/服务端运维；蜂窝候选[BG95](https://www.quectel.com/product/lpwa-bg95-cat-m1-cat-nb2-egprs-series/)的SKU/运营商LTE-M/NB-IoT支持、PSM、覆盖、SIM资格和费用都待确认。禁止用海外频段模块或普通消费SIM价格默认代表澳洲IoT服务。网关USD150及蜂窝未来USD1–5/月仅规划敏感性，非观察价格/已订阅服务。
