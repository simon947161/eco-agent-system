# ClimateOS HEAT–001 P1｜独立科学评审提纲

**独立科学评审状态：PENDING。** 供评审者填写。评审基准为 Draft PR #179 的已验收提交 `5a2039a2753142b2eb17665da2dba6c4a8648b14`，公式版本 `HEAT-P1/1.0.0`。2026-12-01 核对时，PR 仍为 Draft。Founder 接受的范围是合成能源会计、可重复测试和反例识别。冻结输入与运行记录中的 `FOUNDER_ACCEPTANCE_PENDING` 是出具时的历史字段，后续 Founder 决定见 Issue #176。[验收回执][accept] · [固定提交][commit] · [运行记录][passport]

**待回答的问题**　同一批用户在同一小时获得同一温级、同一数量的热服务时，余热网络相对哪种分散供热方案节约一次能源、降低部分寿命碳？哪些假设使差额跨过零点？请分别记录算术是否复现、比较是否公平、物理假设能支持多强的解释。全篇数值均为 **SYNTHETIC**。

## 一、从建筑交付表开始，向上游复核

| 复核对象 | 请评审者检查 | 证据 |
| --- | --- | --- |
| 功能单位与反事实 | 在同一情景内，逐一比较 R0（独立锅炉）、R1（就地空气源热泵＋备用锅炉）、L（紧凑热网）、T（错位热网）。按 UTC 非闰年 8,760 小时，分别核对供暖 45/35 °C 与生活热水 12→60 °C 的交付量。中央情景各臂年交付 909.420 MWh。年度相同仍须排除某小时欠供、用热用途互换或温级不足。舒适度与可靠性只由这些服务条件代理。 | [实验边界][spec] · [冻结小时输入][hours] · [逐时账][hourly] |
| A 的原排热与截取 | 固定 A 工艺产量，中央毛余热 150 kW。逐时核对“毛热＝原排口旁路＋截取”“截取＝低温管损＋蒸发侧取热”。检查归属回收的源工艺增量能耗取零、余热无既有用途、原冷却辅机差额取零这三个假设。如果原热已有用途，指出哪项替代收益需要重新论证。R1 从空气取热须有独立入口。 | [合成参数][inputs] · [计量公式][spec] · [表计重建方程][meters] |
| C、B 与系统总边界 | 核对热泵冷凝热＝冷端取热＋压缩机电，锅炉燃料＝锅炉供热＋烟气等损失。B 端只加总供暖与热水两项服务。两段循环泵电均入购电，电机散热列入出口。将九个节点的内部热流抵消，再核对全系统的输入－输出－库存变化；每笔内部转移的源、汇、时刻和标识应唯一。 | [逐时账][hourly] · [九个节点与系统方程][meters] |
| 空间与输送损失 | L 的 A–C/C–B 为 80/40 m，T 为 120/180 m，均为合成单程沟长，每沟含供、回两根管。T 只有 A–C–B 两段。检查供回热损与往返摩擦是否各计一次，复核启停、固定温差、等效压降、泵效率假设。先看等长时 L/T 差额是否消失，再分别替换冷、热段长度。长距离算例尤其依赖定温近似。 | [布局与换段对照][spatial] · [预登记][prereg] |
| 储热与时间边界 | 对相邻两小时核对“期末＝期初＋充热－放热－静损－期末弃热”。检查非负、容量与充放功率上限，上一小时期末必须等于下一小时期初，各臂年初年末均为零。移罐到 B 后，充热须先经过高温段，放热可直接供 B。检查末日停充及末小时弃热是否影响容量比较。 | [储热规则][spec] · [罐位与停供配对账][paired] |
| 火用与温级 | 用绝对温度、实际冷热端温差和参考环境 293.15 K，从电功与热量分别重算 COP、卡诺上限和循环火用损毁。等温端用 Q(1−T₀/T)，A 与 B 的变温水流按温区间核算。检查 R1 冷端低于参考温度时的符号，以及固定二定律效率、理想二次换热和简化除霜如何影响 R1 与 L/T 的公平性。解释限于所列循环和交付温级。 | [火用与热泵公式][spec] · [参数][inputs] · [重建代码][meters] |
| 一次能源、碳与经济边界 | 从购电、购气独立重算一次能源及运行碳，购电一次因子只乘一次。部分寿命碳另计给定制造量，列明制冷剂泄漏、燃料上游、更换和退役缺项。成本以合格交付 MWh 为分母，复核所有臂的备用锅炉资本、维护、沟管与储罐。检查 20 年、5% 实折现率、合成年重复、电价与燃料价对排序的影响。 | [输入及单位][inputs] · [公式][spec] · [分情景总账][annual] |

**手算抽查点。** 中央 L 的年度值经舍入后，A 端截取 703.86 MWh，扣低温管损 9.28 后进入蒸发器 694.58；加压缩机电 190.64 得冷凝热 885.22。B 端网络交付 873.75，加备用锅炉 35.67，等于 909.42 MWh。请从未舍入的逐时读数重建这两端，并指出两端之间的储罐静损、高温管损及单列泵电。年度例子用于认清表口，判定守恒须用逐时值。[原始逐时账][hourly] · [热流示例][founder]

## 二、优先复核会改变结论的反例

差额统一取“联网减指定对照”，按未舍入值判号。一次能源、运行碳、含假定制造的部分寿命碳、平准供热成本应分别作答。只有一次能源与部分寿命碳相对**同一对照**均下降且超过重算容限，才符合登记的该情景“双改善”条件。各压力情景未赋概率权重。[预登记判据][prereg]

| 合成反例或空效应 | 对照、预期读数与评审问题 |
| --- | --- |
| 低源温与低效率 | T 相对 R1 的年度一次能源差从 −206.84 变为 +192.44 MWhₚ。源温 40→25 °C 与循环效率系数 0.49→0.34 同时改变。请另查效率固定为 0.49 的温度单因素组，区分温度效应与联合效应。[空间敏感性][spatial] · [单因素配对结果][paired] |
| 长管与等长对照 | 极长线路组 T 的年高温管损达 645.70 MWh，相对 R1 多用 362.44 MWhₚ。回到同长度、同管件、同控制时，L 与 T 应等效。请同时复核物理参数是否解释差额，以及极端距离下的近似局限。[换段、等长与长管组][spatial] |
| 季节错配与罐位 | 严重错配组 L 在 1 月仍旁路 107.93 MWh，7 月仍需锅炉补热 75.60 MWh。该组全年需求已变，只在组内配对。另在中央组将同一只罐从 C 移至 B，两布局的热干管峰值均下降 90 kW，全年入口热量反而各增约 4 MWh。请区分削峰、减少备用与全年节能。[季节对照][spatial] · [罐位和容量对照][paired] |
| 运行碳与成本分别反号 | T 相对 R0，电网因子 0.40→0.99 kgCO₂e/kWh 时，年运行排放差 −113.55→+3.49 tCO₂e。可用“避免的燃料排放÷新增购电”复算中央调度下的打平因子，约 0.9724 kgCO₂e/kWh。另在电价、沟价与折现率一同上调时，成本差 −5.53→+112.68 AUD/MWh。逐项写明比较臂、单位及同时变化的输入。[输入及压力条件][inputs] · [结果账][annual] · [差额说明][founder] |
| 热源使用权与服务失败 | 全年禁止截取时，A 毛热仍由原排口释放。L/T 的运行一次能源应回到 R0 水平，既有网络资本与制造排放仍在账内。7 月停供且备用仅 1 kW 的故障例应返回 `UNMET_SERVICE`。请核对欠供样本已排除出收益比较。[停供记录][paired] · [补充机器账][control] |
| 排热去向与气候外推 | 原排口、沿线、设备间、罐房的释放量均可核算。请逐项指出从这些量推到受体温度、人体暴露或生态响应尚缺的证据。H2 真实受体响应保留 `UNKNOWN`；H3 全球降温保留 `NOT_TESTABLE`。两者均不能从局地账闭合或运行碳下降推得。标记路权、受体超限的合成试验仅检验否决规则。[预登记][prereg] · [回放回执][receipt] |

## 三、复算与评审意见记录

1. **核对版本与输入。** 在上述提交的仓库根目录，对照运行记录的输入、代码与输出 SHA-256。压缩逐时表跨环境比较时使用解压后的内容哈希。记录实际使用的提交、Python 版本和命令。[运行记录][passport] · [统一回放入口][verify]
2. **复核归档结果。** 已归档的离线命令为 `python -B docs/tasks/climateos_heat_001/p1/verify_p1.py`。回执报告 34/34 项通过（主账 27、补充 7）；中央情景 35,040 行，每行 24 条能流，重建 10 个控制体的最大绝对残差低于 9.05×10⁻¹⁰ kWh。逐时控制体容限为 10⁻⁷ kWh，年累计有符号残差容限为 10⁻⁵ kWh。主包 13 组与补充 12 组含重复对照。请将评审者实际复算的项目与这些归档读数分列。[机读回执][receipt] · [测试与故障记录][tests]
3. **检查故障与否决。** 查阅注入能量不守恒、重复表口、非法或不连续库存、超卡诺 COP、漏记泵电、单位错配、欠供时的失败路径。对能量守恒、服务等价、收益反号各选一项，从输入和表口独立推导，记录最大偏差或首个失败的情景、臂、UTC 小时与表名。对“无法判定”列出缺失证据。[主账测试][testcode] · [补充测试][testextra] · [表计重建][meters]

| 评审者填写 | 记录内容 |
| --- | --- |
| 评审者、日期及复算范围 | 姓名／专业；提交 SHA；实际抽查的情景、臂、小时、脚本或独立算法 |
| 每项判断 | 待核命题；认可／有条件认可／发现矛盾／证据不足；原始表口或固定链接；复算值、归档值、单位及容限 |
| 对结论的影响 | 哪一项比较或符号会改变；依赖哪些合成假设；最小复现步骤；仍有分歧或所缺证据 |

本提纲记录截至 2026-12-01 的评审基准。**独立科学评审为 PENDING，工作停在 P1，#179 保留 Draft，不合并、不部署、不启动 P2。** [Founder 验收边界][accept]

[accept]: https://github.com/simon947161/eco-agent-system/issues/176#issuecomment-7263992593
[commit]: https://github.com/simon947161/eco-agent-system/commit/5a2039a2753142b2eb17665da2dba6c4a8648b14
[passport]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/results/P1_RUN_PASSPORT.json
[spec]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/P1_SYNTHETIC_ENERGY_LEDGER_SPEC.md
[hours]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/controls/paired_hours.csv.gz
[hourly]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/results/P1_HOURLY_central.csv.gz
[inputs]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/P1_SYNTHETIC_INPUTS.json
[meters]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/independent_meter_check.py
[spatial]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/P1_SPATIAL_SENSITIVITY.md
[prereg]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/P1_SPATIAL_CONTROL_PREREGISTRATION.md
[paired]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/P1_PAIRED_CONTROL_REVIEW_CN.md
[annual]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/results/P1_ENERGY_EXERGY_CARBON_LEDGER.json
[founder]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/P1_FOUNDER_ACCEPTANCE_CN.md
[control]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/controls/P1_PAIRED_SPATIAL_CONTROLS.json
[receipt]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/controls/P1_REPLAY_RECEIPT.json
[verify]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/verify_p1.py
[tests]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/P1_FALSIFICATION_AND_TEST_RECEIPTS.md
[testcode]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/test_ledger.py
[testextra]: https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/test_spatial_controls.py
