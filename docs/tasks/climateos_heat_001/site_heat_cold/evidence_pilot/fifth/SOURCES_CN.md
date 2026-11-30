# 来源、检索范围与重放

## Røros 的冬季记录能追到哪一层

| 本轮复核的位置 | 核验结果 |
|---|---|
| Vhile（2025），图 6.6–6.8 与附录 A，PDF 第 93、99–102 页 | 第 101 页截图读取 `Data separator og sparevannstank.xlsx` 的 `sparevannstank`，日期列 `Unnamed: 0`，温度列 `#1`、`#2`，与图 6.7 图例 T1/T2 对应。第 93 页另有 `master_data.parquet` 和按 `timestamp` 排序的过程；这个文件名不足以证明包含所需冬季全部标签。第 99 页示例把 `vann_CIP_Vacc_m3_min` 与工艺水分别重采样、累计，所取区间在 2024 年。示例未给出 2025 窗口的两座清洗站逐行数据。第 93 页的不确定度计算用指定仪表通道和假设的相对误差，未提供 HW-04 的现场校准记录。[论文及公共档案](https://nva.sikt.no/registration/0199c7fb0bd9-07065dee-9951-4d9b-a61c-711bd9604b01) |
| 图 6.12，印刷页 36，PDF 第 49 页 | SINTEF 提供的图为储罐及排放路径水量的月指标。2024 年一季度标签依次为 241、252、314；2025 年为 152、141、102。图中未标水量单位，未把任一数字换成 L/h 或 m³。作者还记录部分日子预洗会用尽储水，因此不能把全部水量归为最终排水。[Vhile §6.2.5](https://nva.sikt.no/registration/0199c7fb0bd9-07065dee-9951-4d9b-a61c-711bd9604b01) |
| 第 102 页的热量比较 | 原代码将固定温度法减实测温度法，用实测温度法作分母。合计比较继承 [#201 的原图读点](../grade/vhile_points.json) 与[读图函数](../grade/replay.py)，15 日中有 13 日两线可分开，1 月 23、28 日遮盖。复算作者口径时使用两条曲线的近似合计，未断言与作者全时段原表相等。上述温度敏感性和月量比较属于两个不同指标。 |
| NVA 原件与 Zenodo 版本 | 查 NVA 该记录只有一件开放 PDF；PDF 本身没有嵌入附件。Zenodo 版本清单有 v1（15111145，限制访问，公开清单无文件名）及 v2（22877098，开放，有 README 与三个 CSV）。v2 的说明写明采集窗口是 2024-01-01 至 2024-12-31，数字观测的 525,564 个时标已由 #201 复核。DataCite 按论文题名检索返回这两个版本以及父 DOI。不能推断 v1 的非公开内容。[NVA 元数据](https://api.nva.unit.no/publication/0199c7fb0bd9-07065dee-9951-4d9b-a61c-711bd9604b01) · [Zenodo 版本清单](https://zenodo.org/api/records/22877098/versions) · [v2 文件](https://zenodo.org/records/22877098) · [#201 完整回执](../grade/receipt.json) |
| 项目汇报和工步文件 | 依次以厂名、HW-04、原工作簿名、`dumpventil_qdot_Vacc_ekte`、`vann_CIP_Vacc_m3_min`、日期和挪威语清洗词查公开文库。ENOUGH 确认做过独立流量比对，附图区分储罐、清洗、混合工艺和排放。2025 年 1 月同厂海报展示月能量。行业卫生指南列举清洗运行参数，但不提供该厂逐批日志。已查来源未给温度窗口的校准参比点、HW-05/07 净取水与有效配方。项目仪表盘在登录后，未接入。[CORDIS 成果索引](https://cordis.europa.eu/project/id/101036588/results) · [D6.8 §5](https://enough-emissions.eu/wp-content/uploads/2026/02/Report-on-Dairy-Demonstrators.pdf#page=11) · [同厂海报](https://hthp-symposium.org/media/2387/132_poster_ntnu_energy-flows-and-heat-recovery-in-a-norwegian-co-dairy-utility-system.pdf) · [挪威食品安全局收录的行业指南](https://mattilsynet.no/mat-og-drikke/matproduksjon/melk-og-meieriprodukter/meieribransjens-retningslinjer-for-god-hygienepraksis) |

Flood 在 2025 年底至 2026 年初测的是用水后的明沟和工艺排水，未直接量排水流量。未把这组温度移至 HW-04，也未借用 NÖM 的清洗数据。[Flood 档案及附件](https://nva.sikt.no/registration/01a066118f67-887a7769-13c5-410d-974c-44bfc015296a)

## 第五厂筛选

- **Old Caz Brewery。** Greene、Webley、Patel、Lipp 为加州能源委员会提交项目 PIR-19-005 终期报告。图 15–18 识别烟气、预换热、热侧回路、城市供水、热水罐及清洗用途。表 4 是现场的五组双侧配对值；紧邻的表 3 属于实验室，表 5 属于另一家酒庄。CEC 官方成果页列出终期报告。检查报告 PDF 的两份内嵌附件，均为 HTML 无障碍检查报告。控制器确实记录 CSV，未在这些公开成果中见到 CSV、工步目标或校准参比表。美国能源部公开的同项目团队汇报给出相同五行数值，另有按月、分流量工况的耐久性图；两份报告不构成十次独立观测。[CEC 成果页](https://www.energy.ca.gov/publications/2025/demonstrating-replicable-innovative-large-scale-heat-recovery-industrial-sector) · [CEC 原始报告](https://www.energy.ca.gov/sites/default/files/2025-01/CEC-500-2025-001.pdf) · [DOE 汇报第 12–14 页](https://www.energy.gov/sites/default/files/2024-11/bto-peer-2024-21902-high-performance-lower-cost-plastic-heat-exchangers-patel.pdf#page=12)
- **其他接近所需字段的实测资料。** Alvarez 等的工业 UHT 清洗试验按 5 秒采集，表 1 分列工步、进出口运行温度及排出体积。图 2 区分开路和闭路，循环流量计的精度说明不能直接证明终端净流量校准。Walmsley 等的乳品厂连续六天实测总取水，测点同时服务四个 CIP 用户和高压水枪；论文以一个标注的蒸发器余热流量说明系统，未给同钟的分工步源、需实测表。[UHT 作者原文 pp.809–814](https://www.ges-sa.fr/wp-content/uploads/2014/10/Alvarez_JDS_2010.pdf#page=2) · [四条线共用的热水表，图 1–2](https://researchcommons.waikato.ac.nz/server/api/core/bitstreams/69c836f4-ec82-4c38-a3ef-dd5adb27ead9/content#page=2)
- **最接近的清洗端数据字典。** Schneider Electric 与 DrivenData 公布的 Rinse Over Run 有 2 秒时间戳、供回流量、回流实测温度、清水阀、排水阀、回收阀和工步标签。公开配方元数据只用 0/1 表示执行哪些阶段，未给各阶段最低交付 °C，字段字典也未列校准记录。回流液可去排水或回收，阀门状态和流量必须成对判断。这是不同来源，本轮仅核查其公开字段定义，不与 Old Caz 的设备数据拼接。[主办方字段和配方定义](https://www.drivendata.org/competitions/56/predict-cleaning-time-series/page/125/) · [配方发布说明讨论](https://community.drivendata.org/t/data-not-starting-with-the-pre-rinse/3018)

## 核算、原件与重放

- [Old Caz 数值输入](old_caz.csv) 从表 4 转录热、冷两侧流量、入口和出口水温及发表热功率共七列。采用美国液量加仑（3.785411784 L），按水的密度 1.0 kg/L、比热 4.18 kJ/(kg·K) 折算。热侧释热率为 `流量 × 3.785411784 / 60 × 1.0 × 4.18 × (入口温度 − 出口温度)`，冷侧反向取温差。残差用未舍入的两项相减。所得为特定工况下的功率；没有持续时间，无法积分为厂内实际交付的 kWh。报告未给足够信息传播计量不确定度。示例 70/80 °C 仅用于说明目标对判断的影响。
- [证据登记](evidence.json) 中的 `source_temperature` 对应 Røros 的进罐点、Old Caz 换热器的热侧入口。`false` 表示在相应公开窗口未达到判决条件。代码复用 #201 的逐窗口检查，不从不同工厂或日期补列。两阶段的[判据先于本轮计算提交](https://github.com/simon947161/eco-agent-system/commit/c9cf2583f8e8fde22050772e1e418e5863bc56c4)。
- 原件核验时读取 DOI 档案中的 Vhile 论文、CEC 终期报告和 DOE 汇报。按顺序，三者 SHA-256 为 `3623788fd8f531ea73f00b07b536ffe93dae40f4dfe11293f4077e192b989df2`、`918201e68db99162573c02909544779c25e56839e69071baa76ea05e2b1d9ae8`、`ad7f65dd0aaf54a19f0891e961387842f98726c33e4ace9252e64e085e07324b`。保存数字事实及其出处。Vhile 图 6.12 可用 2024 年 5 月标注的 476 校定柱高，六个所用标签与柱高相差均小于 2 个原图单位。CEC 表 4 的图像与 DOE 第 13 页逐格核验。[Vhile 原件](https://nva.sikt.no/registration/0199c7fb0bd9-07065dee-9951-4d9b-a61c-711bd9604b01) · [CEC 原件](https://www.energy.ca.gov/sites/default/files/2025-01/CEC-500-2025-001.pdf) · [DOE 原件](https://www.energy.gov/sites/default/files/2024-11/bto-peer-2024-21902-high-performance-lower-cost-plastic-heat-exchangers-patel.pdf)

在本目录使用 Python 3.10+ 和 Pillow 重放。第三条需要已下载的三份原件和 pypdf。本次使用 Pillow 13.0.0、pypdf 6.21.4。脚本只读本地资料。

```sh
python replay.py --check
python test_replay.py
python verify_originals.py /path/to/vhile.pdf /path/to/cec.pdf /path/to/doe.pdf
```
