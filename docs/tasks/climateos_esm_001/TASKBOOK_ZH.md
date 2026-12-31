# CLIMATEOS-ESM-001 / P0 — 地球系统模式与人地耦合接口研究
日期：2027-01-01 AEDT | Founder: Simon Shu | 执行：HOME-GPU-01 Codex（待真实 ACK）| 独立验收：ChatGPT。
状态：AUTHORIZED / TASKBOOK / NOT HOST-ACKED；本文件是已授权研究任务书和初审证据，不是执行报告或科学准入。
唯一主线：[Issue #150](https://github.com/simon947161/eco-agent-system/issues/150)。本编号为其外部模式互操作研究索引，不创建平行耦合引擎或新 Issue，不接管原批。固定 main BASE 5b595995bd49403b403b420ef7e26fa664353e89；只读参考 [PR152 D](https://github.com/simon947161/eco-agent-system/pull/152) cf91e4a061341bc33d16400bcf4c6a2c2817aa65（Draft/open；科学准入未假定）。本任务独立分支 research/climateos-esm-001-p0；任务书提交后以真实远程 SHA 为 TASKBOOK_HEAD。

## 1. 科学问题与最小决策
成熟 ESM 的已发布、权利明确的输出是否能通过现有 ClimateOS/CCZPS 共享状态和证据链成为区域环境设计的**外部边界条件**，而不是把全球气候格点冒充本地预测？比较三条路线：A 不接入；B 读取标准化 CMIP6 输出并做最小契约与合成拒绝实验（推荐）；C 移植或联机运行完整 ESM（本轮不授权）。受益者：研究与规划/设计者；无商业收益、外部伙伴、付费意愿或预测技能的预设。评价功能单位：一份可重放的、带出处和时空语义的外部情景字段进入或被现有证据门拒绝。成功仅证明接口可审查，非运行 ESM、降尺度可靠或本地骤旱技能。

## 2. 已核查线索与分级（2027-01-01，官方/原论文优先）
逐条保存 claim、来源 URL/DOI、原始口径、获取日期、版本、证据等级、限制、复核结果。初审如下：
- 演讲：公开的[节目预告](https://kandian.sina.cn/article_1831650534_6d2cc4e604001q324.html?from=science)确认《2027科学跨年之夜》袁星讲“寰”；[国科大主页](https://people.ucas.edu.cn/~0036147)确认研究身份及方向。正片/官方完整逐字稿未取得，宣传摘要不等于演讲原话，标 PARTIAL；查正式电视台、组织方记录及时间段，取不到标 UNVERIFIED，不编造引语。
- 骤旱：Yuan et al., Science 2023 [DOI 10.1126/science.abn6301](https://doi.org/10.1126/science.abn6301)、[PubMed](https://pubmed.ncbi.nlm.nih.gov/37053316/)、[作者团队说明](https://hymed.nuist.edu.cn/2023/0414/c8047a219777/page.psp)。1951–2014 的研究指出约74% IPCC SREX 全球**分区**中向更快速干旱转变；不是74%陆地面积当前发生骤旱，也非74%区域同等显著。2022长江是线索，具体限电归因和因果链另证。需要次季节时间支持、土壤湿度百分位/骤旱定义、蒸散与降水异常；月平均不能推断骤旱爆发速度。
- 曾庆存：[中科院个人报道](https://www.cas.cn/xzfc/202401/t20240112_5000270.shtml)、[院士简历](https://iap.cas.cn/qt/zthd/zqc2019/personal/)、[历史报道](https://www.cas.cn/cm/202407/t20240724_5026827.shtml)。半隐式差分法以快过程隐式、慢过程显式处理并成功实现原始方程预报；史料分别记1960冬上机及1961首图/学位，须区分计算、发表和业务化，不强行统一具体年份。2048单元、60%准确率、1962业务化待一手史料。历史[报道](https://www.cas.cn/zt/sszt/75yq/zlzq/202409/t20240913_5031747.shtml)记录早期CO2倍增约1.75℃及1992 IPCC补充报告引用，仍需定位原论文/报告页，不能直接当代ECS。
- 寰：[装置验收](https://earthlab.iap.ac.cn/news/86.html)确认2022-10-17验收，[装置简介](https://earthlab.iap.ac.cn/about/index.html)说明模式/数据/计算支撑，[2022报道](https://www.ncsti.gov.cn/kjdt/xwjj/202212/t20221219_104911.html)报道试运行及软硬件自主化率超90%，具体分母、审计方法未明，不等同软件许可或全部代码独立研发。
- CAS-ESM2.0 [2023发布](https://www.cas.cn/cm/202311/t20231120_4986217.shtml)、[IAP官方开源通知](https://iap.cas.cn/gb/xwdt/zhxw/202403/t20240328_7058755.html)确认2023-11-17对外发布、8个组件及约270万行；[装置系统构成](https://earthlab.iap.ac.cn/about/syscomposition.html)另载约400万行与高分辨率配置，统计范围/版本未定，不合并数字。15.9 PFLOP/s = 15.9×10^15 FLOP/s，峰值≠持续吞吐。模型介绍早于2023发布：[Zhang et al. 2020 JAMES](https://doi.org/10.1029/2020MS002210)，[CAS 2020](https://english.cas.cn/newsroom/research_news/earth/202012/t20201229_260961.shtml)，确认大气 IAP AGCM5.0、海洋 LICOM2、陆面 CoLM、海冰 CICE4、气溶胶/化学 AACM、植被 DGVM、陆地BGC、海洋BGC；文献说明另有WRF区域组件，不把所有分辨率/配置当成CMIP6实际输出。模型已有碳循环和人类排放情景，不等于有动态社会经济反馈或可控天气。全球变化情景不是短期天气预警或精准场地预报。
- [CAS-ESM官方源码入口](https://earthlab-data.iap.ac.cn/sdo/detail?id=654dc9b8bebd4b87648c069e&firstDataId=654dc9b8bebd4b87648c069e) 已找到，但公开页面未呈现完整元数据/许可，含登录、权限申请提示。代码版本/归档 DOI/文件清单/许可证全文、第三方组件条款及商业再分发权限均 UNKNOWN。只可引用官方论文和入口；未获合法授权不下载受限代码、不注册/联系、不复制、不移植，不贴源码到MIT仓库。即使源代码下载成功也分别审查模式、组件、输入数据、输出及再分发许可。
- 不能以局部模型试算宣称台风控制、暴雨迁移有效；因果、风险、跨境治理与外场实验不在P0，严禁实际气候干预。本轮不构建任何地球工程操作方案。

## 3. 六个对象的比较基线（不是六个同类模型）
|对象|类型/能力|公开核验入口与权利门|P0定位|
|---|---|---|---|
|CAS-ESM2.0 (CAS/IAP)|全球物理气候、化学、碳循环；8分系统|见上；源码发布已证实，许可正文UNKNOWN；[CMIP6数据 DOI](https://doi.org/10.22033/ESGF/CMIP6.1944)|中国模型对照、用数据不移植代码|
|ACCESS-ESM1.5 (CSIRO/ACCESS-NRI)|全球耦合气候、陆海碳循环|[配置/模型](https://docs.access-hive.org.au/models/access_models/access-esm/)；[运行指南](https://docs.access-hive.org.au/models/run_a_model/run_access-esm/)：配置CC BY 4.0，部分组件要求MOSRS许可/NCI账户；勿混为全源码许可；[论文](https://doi.org/10.1071/ES19035)|澳洲优先对照；不是Cooma站点预测|
|CESM2 (NCAR/UCAR)|全球耦合模型，组件与编排参考|[仓库](https://github.com/ESCOMP/CESM)、[使用条款](https://www.cesm.ucar.edu/models/cesm2/copyright)；宽松条款含版权/免责/不背书，逐组件核验；区分生产版本和开发版本|架构、模型端口及独立对照，不编译|
|UKESM1/1.1|全球物理、化学、气溶胶、植被、生化|[NCAS文档](https://cms.ncas.ac.uk/unified-model/configurations/ukesm/)；UM/MOSRS授权及Rose套件访问条件|受许可约束的模型对照|
|CMIP6 (WCRP)|国际模式比较协议/分布式**输出来档**，非单个模型|[ESGF访问](https://www.wcrp-cmip.org/cmip-data-access/)、[条款](https://wcrp-cmip.github.io/cmip7-guidance/latest/CMIP6/terms_of_use/)；逐中心/数据集核对许可证、归因、errata、版本；不默认全可商用|首选外部边界字段途径|
|Destination Earth (EU/ECMWF)|数字孪生平台/高分辨率气候适应产品，非单一ESM|[Climate DT Gen2](https://www.ecmwf.int/en/forecasts/dataset/destination-earth-digital-twin-climate-change-adaptation-gen2)、[DOI 10.21957/79c6af3105](https://doi.org/10.21957/79c6af3105)、[数据指南](https://platform.destine.eu/docs/climate-dt-user-guide/doc/data/index.html)：账户、Polytope/HDA及专门数据条款|借鉴供数方式；不注册、不调用受限服务|
逐行补全版本、分辨率及网格/历法（明确对应CMIP6哪个试验和成员）、组件/交换量、可得变量、代码及数据权利分别记录、算力、澳洲适用性、已知偏差、取得方式、适配成本、未解决证据。不得按代码行数排名科学质量。若访问不明用 UNKNOWN/DATA_NOT_READY。

## 4. 与现有体系接口（只读审计，非生产实现）
主线已经存在 PR152 的 cczps_lite/integration/earth_system_coupling/{state,ports,models,diagnostics}.py 和 [MODEL_INTERFACE](https://github.com/simon947161/eco-agent-system/blob/cf91e4a061341bc33d16400bcf4c6a2c2817aa65/docs/tasks/climateos_earth_system_coupling_lab_001/MODEL_INTERFACE.md)、[COUPLER_DESIGN](https://github.com/simon947161/eco-agent-system/blob/cf91e4a061341bc33d16400bcf4c6a2c2817aa65/docs/tasks/climateos_earth_system_coupling_lab_001/COUPLER_DESIGN.md)。已见 ModelPort.initialize/step/inspect/checkpoint/reset/evidence、提案后原子提交，共享字段、重网格和守恒门；当前局部矩形、Gregorian、场/季节支持有边界，球面/三维/非规则格网及其他历法不要偷偷转换。此代码在冻结 Draft，不声称 main 已有或授权修改。
只读联查 #93/#97（气候驱动本体）、#173（热）、#210（DESF）、#252/#256（CCZPS分歧与反证）、#278/#282（太阳几何与Living Earth六循环）、#286（数学）；不接管、不重新执行、不修改任何冻结PR、未验收结果、工作队列、私人EcoEngine旧资产。
- ClimateOS：外部 provider/source registry + provenance/uncertainty + Evidence Passport 准入；不写实时状态。
- EcoEngine：以外部已对齐的边界/强迫值提供**候选**输入；区分状态（K、kg m-2）、强度/通量（W m-2、kg m-2 s-1）、区间累计及广延量；非守恒字段不用守恒积分。资料许可、QC、范围不符合拒绝。库存变化=净输入+净源汇；交换符号两侧相反；不将耦合残差为零视为真实验证。
- Living Earth：读取原有模型输出/场景元数据与时间轴，显示尺度、情景、模式成员、证据类型、置信限制，不能把情景动画当区域预测，不改UI。
- GEGG Science API：拟议只读模型注册、时间对齐、单位/守恒检查的接口角色；只写公开可审查的概念契约，不披露私有端点/密钥/用户数据、不调用或改动实际服务。
建议最小只读字段契约：schema_version, model/source_id, experiment_id, member_id, grid_label, variable_id, standard_name, unit, value_kind, sign_convention, spatial_support/CRS/area, time_start/end/calendar/cell_methods, available_at, version, retrieval_url/DOI, citation, license_status, checksum（未下载null）, quality, uncertainty_kind/range, processing_history, evidence_class (MODEL_SCENARIO/OBSERVED/SYNTHETIC), admission_status。区分观测/重分析/情景/合成，缺测拒绝而非填零；一致时空比较不能代替独立验证。CMIP6样本先选 tas(K)、pr(kg m-2 s-1)，如有余力 mrso(kg m-2) 并核对各模型定义/深度。pr的区间积分用实际秒数，1 kg/m²液态水约1 mm，非月均量直接当日雨量；K到°C仅作温度尺度转换。保留原始历法和网格，360_day/noleap先拒绝不支持转换；不由月度推断逐日骤旱，不凭全球平均推局地因果，禁止未来数据泄漏。多成员非独立，不以简单集合离散度冒充概率。

## 5. 半天执行与交付
**最高 4 小时（真实 ACK 后计时），新增费用 A$0，CPU优先。** 0–30min: 安全预检（hostname/角色、仓库/分支、固定BASE与本任务书HEAD、AGENTS/README/ROADMAP/CONTRIBUTING/project-principles、并发锁）；30–100min: 完成来源核验与六对象矩阵，逐源权利判断；100–170min: 核查既有端口/契约、设计字段映射和离线最小可重放测试；170–210min: 执行并记录正反例、形成中文简报；210–240min: 校验差分、提交并交接。若原视频/许可/证据访问必须注册或审批，停止该子项并记录缺口，其他授权项继续；不能因追证超预算。短小已有公开元数据/许可明晰样本仅按需读取，禁止大规模下载、完整ESM运行、超算、云、付费API、账号注册/申请、外部联系、真实数据上传、私人/雇主资料读取、合并、部署、生产改动、P1。
在本任务独立 Draft PR 内只新增 docs/tasks/climateos_esm_001/ 下文档与小型离线合成验证脚本/fixture（标准库优先，无安装依赖，不触碰原代码）。不要重复另建PR。最终输出：
1. CLAIMS_AND_SOURCES.md + SOURCES.json（逐主张的版本/原出处/状态；无原件不伪造hash）；
2. MODEL_COMPARISON.md（六对象完整矩阵、代码/配置/组件/数据权利分离）；
3. INTERFACE_MAP.md + minimal schema/fixture（逐实际文件、SHA、已有/拟议接口、未合并依赖、四应用边界），保守优先；
4. 本地可复现的正反例、命令、输出及测试脚本，明确 synthetic-only。至少：K→°C、降水通量积分、缺测、单位/符号错配、时间错配/不支持历法、网格/面积不匹配、许可UNKNOWN不得准入、未来信息泄漏拒绝，以及情景≠观测/本地预报。若真实无权利明确数据，只用原创合成 fixture，记录 DATA_NOT_READY。用同等服务基线“未接入/读数据契约/不准运行模式”比较成本；禁止只报残差或成功数，反证保留。
5. FOUNDER_REPORT_ZH.md + HANDOFF.json（真实开始/完成/耗时/费用、环境、BASE、TASKBOOK_HEAD、最终冻结HEAD、文件清单、命令与真实输出、测试结果、未解问题、科学准入结论、CRP）。HEAD在回执/PR评论记录而非自引用文件；若用R→D元数据提交，记录二者及唯一差异。
**真实 ACK**：GPU-01实际读取任务书后在 #150 对本编号回复 ACK（主机角色、实际模型/执行入口、BASE、TASKBOOK_HEAD、工作树/并发检查、实际时间、预计预算）；若未收到，还是 REQUESTED/PENDING，不能把Issue/PR存在当领取。任务完成后在独立Draft PR及#150贴真实HANDOFF与最终SHA；无法push报告BLOCKED而不是伪造PR。
**独立验收**：ChatGPT按最终SHA逐文件核对来源与证据、验证差异只在授权目录、确认许可禁入、重放最小测试与数值、记录实际CI/环境（无CI不伪报），给 PASS/PARTIAL/REVISE/BLOCKED/DATA_NOT_READY；文档归档≠科学验收，合成实验≠模型预测技能。任何P1、真实数据接入或工程实现均待Founder另行决策。
最强反证：现有局地耦合状态接口并不适用球面格网、原模式历法或区域推断，若经合理保留原语义仍无法匹配，保持外部证据只读，不推动接入。

## 6. CRP
知识：半隐式时步、八组件耦合、来源级权利、CMIP数据与模型区别；想法：统一状态/通量/时间与证据接口；愿望：由全球情景支持区域与场地设计而不夸大可预测性；推理：优先使用成熟模型输出，利用既有端口与守恒，不重做超算；决策：#150下P0读数据契约，固定基准零费用；未决：完整演讲、CAS许可、历史原始引用、数据/尺度适配与真实准入；行动：真实ACK、限定验证、固定HEAD独立验收；关键词：ClimateOS, EcoEngine, CCZPS, Living Earth, GEGG Science API, ACCESS-ESM, CAS-ESM, CMIP6, DestinE, flash drought, Evidence Passport.
