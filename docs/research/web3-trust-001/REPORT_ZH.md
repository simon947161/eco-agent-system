# WEB3-TRUST-001：成熟信任基础设施研究与有限验证

日期：2026-12-03。状态：**READY_FOR_INDEPENDENT_REVIEW**（研究交付可审阅，不代表科学/生产批准）。任务依据：[Issue208](https://github.com/simon947161/eco-agent-system/issues/208)。基线 main `9eb7577e145e76161f9f1cd8509348b19c2904cc`；独立分支 `research/web3-trust-001-20261203`。

## 结论与采用顺序

建议先采用可追溯字段、来源权限、签名及可保留检查点的传统日志设计，再试点外部标准接口。区块链、token、通用ZKP、TEE不能补上缺失的现场证据、注册权属或工程验证。当前没有足够证据支持生产链部署。已完成27条来源核查记录、32个现有CarbonOS字段及8类缺失字段映射、威胁模型、HEAT证据包映射和实际离线合成测试；源码与实际结果随PR提交。

## P0：已有架构与复用边界

已读取根AGENTS、README、ROADMAP、CONTRIBUTING、项目原则，遍历受影响目录，无子级AGENTS。主架构见[SYSTEM_RELATIONSHIP_MAP](../../00_MASTER_ARCHITECTURE/SYSTEM_RELATIONSHIP_MAP.md)：EcoEngine负责模型、CCZPS支持选择、EcoChain记录证据，不能混作治理授权。现有[Bondo手工证据日志](../../../cczps_lite/integration/bondo_passport_ledger.py)支持本地哈希链及明确的no-run边界；[governance_decision_support](../../../cczps_lite/engine/governance_decision_support.py)只作内部规划支持。复用这些字段和人审规则，本轮不改生产模块，也不向原Bondo合同加入签名执行。

已检查[mission-control能力对照](../../mission-control/research/grok-build/CLIMATEOS_EXISTING_CAPABILITY_CROSSWALK_V0.1.md)及[v2架构索引](../../architecture/climateos_v2_review/README.md)。Trust/Governance Runtime多为文档和已有护栏的组合方向；不存在已验证的跨域agent授权服务。main没有字面NatureHash实现，作为NATUREHASH-TEE-001接口空缺登记，不能宣称硬件可信执行已存在。GEGG在main没有已验证的工业能源客户服务或收费接口。

CarbonOS[PR132](https://github.com/simon947161/eco-agent-system/pull/132)固定HEAD `2ec66ae41ae2e1d4a0f1aaa92aa98c9f0ff4c5b0`，OPEN Draft；已读取研究INDEX与候选实体schema。D3仍DATA_NOT_READY、科学PENDING。HEAT[PR187](https://github.com/simon947161/eco-agent-system/pull/187)固定HEAD `10f739581eb03d0cac71b6a1e35c182a8be4e7a1`，OPEN Draft，L2合同不授权计算。[#204](https://github.com/simon947161/eco-agent-system/issues/204)经Issue接口确认是雷达网页任务；PR接口404不代表Issue不存在。读取其要求不代表本轮执行其部署工作。HEAT P1归档[PR179固定SHA](https://github.com/simon947161/eco-agent-system/tree/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1)只读引用。未导入未合并分支或修改冻结合同。

## P0：标准与2026-11-26至12-03雷达纠错

逐项URL、版本、发布日、事件日、规范状态、访问权限、反证和成熟度见[EVIDENCE_REGISTER.csv](EVIDENCE_REGISTER.csv)，采用建议见[MATURITY_MATRIX.csv](MATURITY_MATRIX.csv)。检索为有界研究，不宣称穷尽一周全部事件；任务只给了技术线索，未附完整原雷达正文，不能称核验过未提供的每一句。

| 技术/线索 | 核验结论 | 对本项目的决定 |
|---|---|---|
| [VC2.0](https://www.w3.org/TR/2025/REC-vc-data-model-2.0-20250515/) | 2025-05-15 Recommendation；数据模型不授予信任 | PILOT，先定义主体/签发者/验证者和状态政策 |
| [W3C周内活动](https://www.w3.org/groups/wg/vc/activity/) | 12月1–2日有扩展Working Draft、Draft Note及GitHub讨论；不是新一轮全部正式标准 | WATCH扩展，发布/讨论/采用分别记录 |
| [SCITT RFC9943](https://www.rfc-editor.org/info/rfc9943/) 与 [COSE receipts RFC9942](https://www.rfc-editor.org/info/rfc9942/) | 均2026年6月Proposed Standard；不能继续把旧architecture draft22当现行终点 | PILOT标准化证据接口；本demo不声称符合 |
| [SD-JWT RFC9901](https://datatracker.ietf.org/doc/rfc9901/) | 2025年11月Proposed Standard；选择性披露，不等于任意零知识计算 | 与VC具体profile分开；有隐私需求再试点 |
| [BBS](https://www.w3.org/TR/2026/CRD-vc-di-bbs-20260910/) | 2026-09-10 Candidate Recommendation Draft | WATCH；不把草案、issue或可用库等同生产互通 |
| [CB-AdES](https://www.etsi.org/deliver/etsi_ts/119100_119199/11915201/01.01.01_60/ts_11915201v010101p.pdf) | TS119152-1 V1.1.1，2026-03；119182-1是JAdES | 纠正编号；CBOR签名不自动构成透明日志或法律资格 |
| ETSI周内工作项 | EN319152-1由11月29稳定草案进入12月1最终草案流程，未来批准日非现时发布 | WATCH，无EN合规声明 |
| [CDOP](https://www.cdop.info/) | 官网称2026年9月推出2.0；repo称2026-05-26起支持新schema，两日期含义不同 | ADOPT字段词汇，PILOT适配；固定tag，勿用漂移main |
| [CAD Trust2.0](https://climateactiondata.org/cad-trust-launches-data-model-version-2-0/) | 发布日2025-10-23，非本周新发布；实际取得2.0.2字典并提取字段 | 元数据互操作不等于发行/注销系统 |
| [RATS](https://www.rfc-editor.org/info/rfc9334/)/[EAT](https://www.rfc-editor.org/info/rfc9711/)/[CoRIM](https://datatracker.ietf.org/doc/draft-ietf-rats-corim/) | RFC9334 Informational、RFC9711 Proposed Standard、CoRIM-12仍Active Internet-Draft | P2只观察，设备状态不等于物理真实性 |
| [ISO/IEC27565:2026](https://www.iso.org/standard/80398.html) | 首版2026-02发布的ZKP隐私指南；只读公开目录/摘要 | 未购全文，不声称条文审计、认证或实现符合 |
| [AAuth](https://openid.net/announcing-the-agent-auth-aauth-working-group/) | 公告11月24日，第一次会议预告11月30日；未取得决议/成熟协议证据 | P2 WATCH，会议日程不当作已落地标准 |
| [EIP8037](https://eips.ethereum.org/EIPS/eip-8037)/[8038](https://eips.ethereum.org/EIPS/eip-8038) | 读取时均Last Call，旧deadline不自动变Final；11月6日EF文章和11月9日更新提及兼容性审计及Hoodi延后 | 本周mainnet激活日期未核实；不承诺未来gas费用 |

成熟实现证据与规范状态分开。[Rekor文档](https://docs.sigstore.dev/logging/verify-release/)提供真实可取得工具和发行签名验证路径，但本轮未安装、上传或运行服务；不能由此推导ClimateOS互通已完成，也不能虚构客户采用率。没有独立审计各生态的生产部署量。证据表明确区分“规范已发布”“供应方称已运营”“本地已测试”。

## P1：CARBONOS-CDOP-001

[40行映射](CARBONOS_FIELD_MAPPING.csv)覆盖现有schema全部32字段和8类缺口；所有非空CDOP路径均在本轮保留的MIT v2.0.0 schema中查到，CAD API字段均在实际下载字典中查到。检查的是字段存在和语义风险，未运行完整CDOP/CAD schema校验、没有转换真实注册数据。

关键决定：candidate_id是本地研究标识；site_id_official是设施标识；均不得填充registry projectId。审批持有人、运营者、土地权利人和碳信用权利人分开。latitude/longitude只可作为有CRS/精度/权限的几何候选，不能自动识别同一信用项目。reported_status的设施运行状态不直接映成credit状态。actual_throughput、gas_capture、science_admission保留证据扩展和null，不能变成发行量、碳价或通过状态。owner_account_id在CDOP标Private，禁止公开链散布；位置细节也有private分类。

[CER](https://cer.gov.au/schemes/australian-carbon-credit-unit-scheme/australian-carbon-credit-units)说明ACCU权属和登记持有人相关；token表示不自动改变登记权属。按[UNFCCC规则入口](https://unfccc.int/process-and-meetings/bodies/constituted-bodies/article-64-supervisory-body/rules-and-regulations)，Article6.4 registry程序v03.0有独立规则。这里是语义研究，不作具体法律/资产有效性判断。跨注册重复、分割/合并序列、发行年份、注销受益人、授权/相应调整必须各留来源；CAD元数据和链上唯一token不能独自排除双重计算。当前所有资产缺口NOT_POPULATED，零注册写入、零凭证。

## P1：ECOCHAIN-EVIDENCE-002

已实现并实际运行原生Node Ed25519签名+摘要链接日志+保留检查点demo，未发明密码算法。公知RFC8032测试向量通过known-answer检查；两个签名key均为公开测试种子，不具生产安全性。代码隔离于研究目录，不改变本地治理或Bondo执行合同。明确的窄ASCII/安全整数序列化不是JCS、COSE、VC或SCITT实现。

测试覆盖改输入、无效签名、错key、未知/撤销key、重放、乱序/删除、尾部截断及坏检查点，并刻意证明“两条被可信见证人签过的分叉仍各自通过”和“签名有效但物理断言未获证实”。这使边界可复算，而不是只写警告。撤销仅为当前传入列表，轮换仅为两已固定公钥；没有历史时间戳/撤销PKI。完整威胁与成本复杂度比较见[THREAT_MODEL](THREAT_MODEL.md)。

## P1：GEGG-VERIFIED-SERVICE-001

读取P1 passport与归档ledger，ledger字节摘要与passport声明匹配。只验证归档链接，没有重跑HEAT。把输入、时钟、边界、单位、版本、结果、残差、人审和signer缺口映成可审阅服务证据包，见[SYNTHETIC_CASE](SYNTHETIC_CASE.md)。签名不把SYNTHETIC变成工业现场结果。

实际执行的一小时教学例：100kW制冷、COP3、60%可回收，压缩机33.333333333kWh、排热133.333333333kWh、可回收80kWh、余下53.333333333kWh。它没有泵耗、管损、储存、季节匹配或热受体响应；不能把80kWh称为节能/减碳。简单反例：无有用供热需求时替代收益0，额外耗电会使净节能为负。真实工程和客户付费意愿均UNVERIFIED。

最小服务建议是证据准备度与计量/边界审计包，加独立工程审核。成本为假设：分析12–24h加工程审核4–8h，按AUD120–220/h得AUD1,920–7,040内部工时情景，非报价。初次签名交接模板另假设2–4h集成、1–2h政策审核；密钥托管、法律和正式信任服务成本未定。本轮付费服务购买0，电力/工时未计价。不推荐把链/ZKP/TEE成本强加到首个服务。

## 验收与下一门

实际命令、测试输出、固定来源与工件哈希见[EXECUTION_RECEIPT](EXECUTION_RECEIPT.md)。本轮20项Node测试通过；另跑既有Bondo与治理支持测试以核查边界，结果以回执为准。未跑全仓、SCITT/VC互通、真实注册、TEE硬件、ZKP电路、HEAT求解或工程现场验证，不标PASS。

交付研究供独立ChatGPT评审，不自批。Issue208保持open，Draft PR只针对main；下一阶段实现、花费、部署、真实客户/数据或外部联系必须Founder另行批准。候选门：先批准一个公开/合成的字段适配及签名profile试点，明确验收/权限/撤销/独立见证，再评估是否需要VC/SCITT。P2仍watch-only。
