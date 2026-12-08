# 数据证据补全报告

## 证据级别

观察 = 本轮公开页面、文件元数据或实际8行响应；继承 = 固定PR213结论；解释 = 对门槛的推论；建议 = 尚待单独批准的新研究。`coverage_L3`是供应方元数据，绝非本轮重算完整率；索引年份不是首末有效观测；HTTP200也可能只是登录页。

## B：OzFlux优先调查

Gingin发布[2025_v2 / DOI10.25901/bff6-n141](https://portal.tern.org.au/metadata/cf502362-4bed-4f6e-9f0d-ca039ba8c74f)的许可和[DAS属性](https://dap.tern.org.au/thredds/dodsC/ecosystem_process/ozflux/Gingin/2025_v2/L3/default/Gingin_L3.nc.das)一致为CC BY4。[文件目录](https://dap.tern.org.au/thredds/catalog/ecosystem_process/ozflux/Gingin/2025_v2/L3/default/catalog.html?dataset=ozflux/Gingin/2025_v2/L3/default/Gingin_L3.nc)报告755492606字节；未获取整文件或其内容哈希。时间维240308，2011-10-13 14:00–2025-06-27 23:30，Australia/Perth，30分钟。DAS的10/80cm原始传感器通道报告95%覆盖，其他通道范围0%–96%，不能把缺失的深层通道默认为可用。

`Sws_0_80cm`、`Sws_0_160cm`名称看似整层，但DAS均写height=-0.10m且没有height_range/聚合权重。它们不能直接作为0–80/0–160cm积分证据。推荐未来仅以明确定深的`Sws_10cma`作为单独端点候选，先查原始校准和L3控制文件。`Sws`也混合-0.10m与-0.06m，不能用于固定测深验证。

[实际小样本](evidence/inspection_results.json)从预先固定索引120000–120007取time、10cm/80cm及各QC，共8时间戳、16个水分值，所有QC=0。它只证明可读取且这些点通过基本格式/范围检查；不是抽样完整性评估，不支持统计技能、因果、根区守恒或恢复事件结论。[PyFluxPro L2](https://github.com/OzFlux/PyFluxPro/wiki/Level-2)把0称为good；[L3](https://github.com/OzFlux/PyFluxPro/wiki/Level-3)可以校正、合并、平均，因此L3不自动等于原始观测，且本文件DAS未给完整flag_meanings。精确处理版本和控制文件仍是准入条件。

[Tumbarumba集合](https://data.ozflux.org.au/pub/viewColDetails.jspx?collection.id=1882717&collection.owner.id=2022264&viewType=anonymous)实际核了2008文件3177977与2026文件3181803。2008只有`Sws`的0–15cm支持，8784记录、旧PyFluxPro0.1.6与TERN-BY-SA-NC；2026有0.05/0.1/0.2/0.3/0.5/0.7m点深及0.15m处height_range0–0.3m、1.25m处1.1–1.4m，但未证明30–60/60–90层平均。2026文件头CC BY4与[实际pre-export条款](https://data.ozflux.org.au/pub/preExportDs.jspx?collection.id=1882717&collection.owner.id=2022264&dataset.id=3181803&viewType=anonymous)TERN BY-SA-NC不一致，未点同意或下载。后者并非完全禁止科研，而是当前权限适用性无法无歧义判定；也不能假定非商业条件适合项目未来使用。新[TERN Tumbarumba2版本](https://portal.tern.org.au/metadata/2909f9e9-48dc-4abb-acc3-cc042701dd42)是2025起另一发布，不能自动解决旧文件许可或深层连续性。

[Wombat当前集合](https://data.ozflux.org.au/pub/viewColDetails.jspx?collection.id=1882713&collection.owner.id=2021351&viewType=anonymous)的2026文件3181805可核到0.1/0.2/0.4/0.5/0.6m。部分height正负号冲突；[历史仪器页](https://www.ozflux.org.au/monitoringsites/wombat/wombat_measurements.html)写到1.5m并不代表该文件含有它。2021风暴及2024重建应拆分仪器年代。许可同样有头部/集合冲突。

BRR-022官方[链接](https://www.bom.gov.au/research/publications/researchreports/BRR-022.pdf)本轮网页访问跳到研究首页；[公开同题报告镜像](https://naturalhazards.com.au/crc-collection/downloads/evaluation_of_daily_soil_moisture_deficit_used_in_australian_forest_fire_danger_rating_system.pdf)取得2769069字节，作者Vinodkumar/Dharssi，CRC报告349.2017，版本日期03/11/2017。本轮提取并渲染检查PDF第22页（印刷18页）§6.2.2：12/20个OzFlux站有深层，作者选接近1m的观测，深度各异；未给三段根区层平均。未验证镜像与现已跳转的BOM版本字节相同，表中的已发表模型分数不是本轮结果。镜像全文/图表不再分发。

## B：其他独立来源与访问边界

[SASMAS论文](https://doi.org/10.1002/hyp.14770)说明垂直CS616覆盖0–30/30–60/60–90cm，按土层厚度限制，20分钟平均；2004–2015校准数据有26站，数据可向作者申请。此异地网络可保持原物理定义，仍需核定每站三个层、校准、三空间组与足够年限。[旧公共档案](https://www.eng.newcastle.edu.au/sasmas/SASMAS/sasdata.html)不是完整论文数据，图形延长到2009不等于可导出校准序列。

[ISMN当前SASMAS记录](https://ismn.earth/en/networks/?id=SASMAS)只列14站、2005-12-31–2007-12-31、0–0.05/0–0.30m；不能套用论文的深层/年限。[条款](https://ismn.earth/en/terms-and-conditions/)要求注册、科研使用、不允许商业用途或原数据转发。没有开户、登录、请求例外或复制数据。ISMN OzNet/SASMAS镜像不能作为新增独立传感器。

[AgVic项目说明](https://agriculture.vic.gov.au/crops-and-horticulture/grains-pulses-and-cereals/crop-production/monitoring-soil-moisture-in-dryland-cropping-areas)描述2011起、小时采样、典型30–100cm每10cm传感器。[Bangerang页面](https://extensionaus.com.au/soilmoisturemonitoring/bangerang/)验证了实际站点入口，未提供足够数据许可/QC/校准证据。不可把10cm间隔的点当10cm层平均，也不可把网站版权扩展为原始数据授权。

[SFS/CeRDI介绍](https://www.cerdi.edu.au/SFSSoilProbeNetwork)描述15分钟、每10cm至1m，存在服务分层；[Probe-Trax](https://probetrax.sfs.org.au)公开页显示登录与深度选择，没有取得具体站点档案。[Wimmera入口](https://wcma.vic.gov.au/soil-moisture-portal/)要求免费注册，并介绍2023新增72站；无新账户。伙伴PPS/AgVic/SFS/FF可能共享探头，不能按门户数量计独立样本。数据级权利和校准仍未知。

2026[东南澳网络综述](https://www.sciencedirect.com/science/article/pii/S2352009426000842)仅作发现线索；直接访问未成功，未声称全文已读或以文章开放许可推断数据许可。上述决策基于分别核验的原始网络入口。

## A：OzNet关闭记录

[实时索引](https://www.oznet.org.au/mdbdata/jsonData.json)948941字节，取得全部索引元数据而非全部观测；其哈希及解析见证据文件。A1为42季、2001–2012；A5为36季、2001–2010；K14为50季、2003–2011及2015–2020。逐季缺口与有效观测仍未知；另对同一已下载索引离线解析全部10个既有候选，见oznet_all10_index.json。A2有2005–2007缺口；K11有2010–2013缺口；K12虽有19个年份标签，但2012–2014缺口且有效观测/QC未知；M1有2012–2013缺口。没有重新联网或重采观测。对三个已发现文件仅HEAD，得到2479104/2479616/1277440字节，内容哈希/实际时间范围仍null。AEST UTC+10、季末发布和12个月embargo是[档案说明](https://www.oznet.org.au/mdbdata/mdbdata.html)的现行说法，非逐文件发行时刻证明。

公开引用要求未明确赋予科研使用或再分发许可。既有校准文件并不能证明当前档案每条观测的QC/维护状态；未以未知许可为由触发外联。A窗口70.641秒后关闭，低于3分钟自设上限和总时间四分之一。

## 观察、解释、预测、建议

观察：明确版本的Gingin可小样本访问，其他主要路径有上述具体限制。解释：原0–90cm所有准入条件仍无法同时满足。预测：本轮没有产生任何预测或真实模型技能。建议：结束补证，单独审议C1/C2；不再无限搜索，也不改低原门槛以获得“通过”。
