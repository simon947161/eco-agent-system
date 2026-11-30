# Ennstal Milch｜公开证据、归属及离线复算

**核查范围**　以 ENOUGH 的奥地利 Demo 3 页面为入口，追踪该页列出的四项合作团队研究及其数字附件，并核对项目交付报告、监测研讨会和 2026 年 CIP 期刊论文。厂名、位置可由项目方直接确认。期刊正文以乳品厂表述，归属依据包括同一 ENOUGH 项目、直接接入的氨制冷系统、12 m³ 热水储罐、两套 CIP 与奶酪车间的相同拓扑，以及共同作者。不同论文的“0 h”不构成相同试验时间。本清单记录截至 2026-12-01 查到的公开范围。[官方案例与四项研究](https://enough-emissions.eu/demonstrator/hthp-dairy-austria/) · [项目交付报告，§6](https://enough-emissions.eu/wp-content/uploads/2026/02/Report-on-Dairy-Demonstrators.pdf#page=16)

## 公开记录覆盖哪些测点？

| 出处 | 实测时钟与字段 | 可用范围及排除理由 |
|---|---|---|
| [项目日图](https://enough-emissions.eu/demonstrator/hthp-dairy-austria/) 与 [监测研讨会，第 14–20、25 页](https://enough-emissions.eu/wp-content/uploads/2023/01/Wagner_Demonstrator-HTHP-Austria_WP6.pdf) | 日图有冷冻水、热泵热水侧温度和体积流量，还有制冷、供热及用电曲线。研讨会有仪表配置和日累计 | 冷冻水流过制冷机蒸发器。热水循环经过储罐并分流。两者都缺少清洗实际净取水序列；这些示例与期刊所选日期的对应关系未公开 |
| Verdnik、Wagner、Wernhart、Rieberer (2022)，[Zenodo 7405056](https://zenodo.org/records/7405056) | 8 个稳态工况含冷冻水进口 2.9–4.3 °C、出口 0.9–1.1 °C、流量 159.5–175.9 m³/h，中间压力 13.5–15.5 bar。另一动态表有 4,270 行，仅 2,143 个不同相对时刻，混有模型和实测。另两表属模型 | 可查设备测点和量级。稳态点无时间戳；动态表的实测转速与储罐温度无法作为净取水或氨流量 |
| Verdnik、Wagner、Rieberer (2023)，[Zenodo 7627820](https://zenodo.org/records/7627820) | 13.5 bar、18 bar 两张表分别 400、748 行。逐文件说明明确两组均为模型输出 | 文件名中有 CIP，表中也有清洗功率，两者均不足以作为实测事件证据 |
| Verdnik、Eliskases、Rieberer (2023)，[Zenodo 10286918](https://zenodo.org/records/10286918) | 逐行公共相对时钟 0–44,845 s。实测列包括热泵热水侧功率、CIP 加热侧入口温度和储罐两层温度。字段后缀 exp，另有 sim | 只积分实测功率。覆盖约 12.46 h。作者 README 的逐文件小标题把序号写作 03，实际数值文件为 02，以归档文件名、表头、单位为准。无清洗用水流量 |
| Wernhart、Verdnik、Pertiller、Rieberer (2024)，[Zenodo 14802917](https://zenodo.org/records/14802917) | 原工作簿两张表均按 OP-Nr. 编列 30 个工况。第一张有冷冻水温度/流量、热泵热水侧流量和中压，第二张并列实测与两类模型评估 | 工况编号不能用作时间轴。工作簿无 CIP 分支净取水量。仅按数值工况号计数，排除格式行、图和汇总项 |
| Verdnik、Eliskases、Rieberer (2026)，[期刊论文](https://doi.org/10.1016/j.ijrefrig.2026.106911) | §4.1 同一观测日的图 5、6、10 以小时为横轴。原始采样 5 s。图 5 是三个热用户的实测热功率，图 6 对照热泵实测与模型，图 10 对照实测与模拟液位和温度 | 公开日图可比较局部时序。式 11–14 按水侧测量算热量，图 9 的蒸汽换热功率用 60 s 移动平均，G 回路的第二台泵流量使用估算。正文说明分散排液及补液没有直接计量。在所列公开附件中未找到本次 24 h 完整配对的逐样本数据 |

## 读图与判决的复核方法

1. 保留论文原图，用左上为原点的像素坐标。图 5 深蓝实线是 CIP I 受热功率，图 6 红实线是热泵实测输出，图 10 顶图红实线是酸罐库存，用左侧体积轴。图 6 的点线、图 10 的虚线均属模拟；人工沿实线确认每个选点，程序检查原图摘要、坐标范围和色值。色值本身不能区分同色点线和实线。[图 5](source/2026/fig05.png) · [图 6](source/2026/fig06.png) · [图 10](source/2026/fig10.png) · [像素坐标](measured_points.csv)
2. 横轴的 0–24 h 分别对应图 5 的 x=104–1944、图 6 的 x=108–994、图 10 的 x=103–1851。纵轴由下向上分别取 y=425–9 对应 0–700 kW、349–9 对应 0–600 kW、329–9 对应 0–18 m³。两个轴各自作线性内插。人工读图时间误差取 ±0.06 h，纵轴取 ±4 像素，再加论文报告的最大功率不确定度（热泵 16 kW，CIP I 保守取 20 kW）。液位差只传播读图误差。以上为判读用误差界，不是统计置信区间。
3. [预登记](PROTOCOL_CN.md)先冻结计量边界、同钟要求及未知事件的处理。论文未给关断阈值。本次看图后另做局部探索，选取中午和下午可辨的升功率片段，用 50 kW 比较，另测 45、75、90 kW。前点上界低于门槛、后点下界高于门槛才构成一次可辨的跨越。区间完全分开才比较先后。重叠须两侧在同一读图时段均高于门槛；它与起点顺序是两个问题。样例经过挑选，不估计全天各类事件占比。对工厂余热和清洗实际净取水的正式判定始终使用预登记边界。
4. [逐行样本](source/10286918/02_Transient_operation_simulation_and_experiment.csv)先按原表单位读取小数逗号，检查有限数与相邻时间差，再将相邻两次实测热功率的均值乘 5/3600 h 做有符号积分。完整窗口含 8,969 个区间；不向两端外推、不用模拟列，也不把积分与期刊的另一观测窗口对齐。

## 资料归属与再分发

四个固定 Zenodo 记录均标注 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。上表列出作者和原记录。本目录保存各记录的原始数值附件（7 个 CSV、1 个 XLSX）和 4 份随附 README，文件内容逐一对照发布方 MD5。本研究的选点、统计、判读和程序由 ClimateOS 编制。原始档案及完整图集可在各 DOI 下载。[12 项校验清单](zenodo_md5.json)

图 5、6、10 出自 Manuel Verdnik、Philipp Eliskases、René Rieberer，*Model-based analysis of the cleaning-in-place system in a dairy supplied by an ammonia heat pump recovering waste heat of a chiller*，International Journal of Refrigeration 186 (2026), 106911。© 2026 The Authors，CC BY 4.0。本目录将原 PDF 相应图像单独导出为 PNG，保留原坐标、图例、实测线和模拟线。用于复核的 PDF SHA-256 为 `2ad2040ab6b1b0cdbb60494758c07ce98de7b6f67ce6d185d4d3071021e7f403`。三幅 PNG 的 SHA-256 在复算入口中逐一固定。[大学公开原文 PDF](https://tugraz.elsevierpure.com/ws/portalfiles/portal/115225011/1-s2.0-S0140700726001106-main.pdf) · [原许可](https://creativecommons.org/licenses/by/4.0/)

## 离线复算

在本目录使用 Python 3、Pillow 和 openpyxl。核验环境使用 Pillow 13.0.0、openpyxl 3.1.5。工作簿只读，程序全部从随附的原始资料取数。

```sh
python -B replay.py --check
python -B test_replay.py -v
```

第一条重建 JSON 并逐字节对照 [回执](receipt.json)。省略 `--check` 可在标准输出取得完整 JSON。第二条执行 10 项检查，包括独立积分、去除模拟值、缺口和重复时间、单位与空值、工况号、门槛敏感性、起点交叉、重叠条件、库存与净取水的区分和日账本核对。从上一级目录另可运行 `python -B fish/thermal_lead/audit.py --check` 和 `python -B fish/thermal_lead/test_audit.py`，对照 #197 的回执及 7 项原测试。
