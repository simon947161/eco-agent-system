# 三条关系怎样复算 · Three reproducible comparisons

2026-12-16 · 三个模型全部为 SCENARIO_ONLY。机构报告只说明为什么值得试。数值情景只读 assumptions.json，evidence.json 是来源和单位索引。输出以 W1、W2、W3 的 JSON 顶层记录来源、对应主张和输入 SHA256，子情景继承该记录。缺失用 null，默认不向任何实际控制器传值。所有范围为逐项压力测试，不是统计置信区间。温度均用 °C，温差用 K。只算运行期，设备制造、电网扩建、资源供应链、服务在外地带来的收益均未知。

## 1 · 英国试验能说明澳洲该怎样移时吗？

**80 个任务 + 逐时平均排放因子 → 改变运行时段并计入恢复开销 → 峰值 −22.8 kW，用电 +4.8 kWh，归属排放 −46.56 kgCO₂e。**

**80 equal jobs + hourly average factors → defer work and count recovery → peak −22.8 kW, energy +4.8 kWh, attributed emissions −46.56 kgCO₂e.** Synthetic NSW-like day. Higher emissions at recovery can reverse the result. No real dispatch or marginal impact identified.

National Grid 报告伦敦 2025 年 12 月连续五天，96 个 GPU，应对逾 200 个模拟事件，部分试验不到一分钟削减三分之一以上，最大降幅 40%。预印本 §4 说 130 kW 集群、22 个调度事件，§5.5 用源于实际电网条件的五分钟碳强度信号。两种事件数口径未核清，不能合并计数。没有据此取得设施全边界、完整恢复电量或年度节电。AEMO 的 NEM 年需求和区域日均 CDEII 不能替代同址分时边际排放因子。

- 每个整点起算一小时，UTC+10 合成日。任务与因子同一索引，天气未观测，冷却按固定比例，不推断温度影响。P[kW] = IT + 0.2×IT + 8。E[kWh] = ΣPΔt，C[kgCO₂e] = ΣPΔt EF。削峰量取两种日峰值之差。
- 60 kW 固定 IT 不可延迟。17 时释放 80 个相同质量任务，各 1 kWh IT。BASE 在 17–19 时运行，SHIFT 在 20–24 时恢复，增加 5% IT 开销，截止日末。FAILSAFE 表示任务开始前信号不可用，按原基线执行。超容量的计划不授予完成率或节电量。
- 基线 128 kW、2016 kWh，移时后 105.2 kW、2020.8 kWh。两者按时完成 100%。移时负荷从 96 kWh 变成 100.8 kWh，因子 0.80→0.30 kgCO₂e/kWh。若后者为 0.95，反多 18.96 kg。两时段同因子且无开销时只削峰。相等排放临界值约 0.762。限额 115 kW 或截止 21 时会拒绝不合格比较。
- 下一步需同一馈线、天气、作业质量和逐时电表记录，包括恢复后窗口和排放因子来源。未向异地传输任务。

## 2 · 节电和降低峰值能同时成立吗？

**室外温度 + 占用 + 热容量 → 空置时放宽设定并在到岗前恢复 → 节电 8.65%，峰值升至 12.78 kW。**

**Weather + occupancy + thermal mass → relax control when empty and restore before occupancy → energy −8.65%, peak 2.65 → 12.78 kW.** One synthetic zone-day. Identical outdoor air volume and zero occupied endpoint discomfort do not prove indoor air quality or actual comfort.

大金与大阪大学案例位于东京一番町东急大厦 ITFOR 部分办公区，约 500 m²，未独立确认楼层总数。2025 年 1–12 月与上年相比，空调及通风少 7912 kWh，报告降幅 24.6%。暖期相应为 4969 kWh、52.1%。算术复核 4969 + 1637 + 1306 = 7912。按四舍五入百分比反推前后年约 32163、24251 kWh，暖期基线约 9537 kWh，并非原始表计。过渡期表列 4/6/10/11 月，脚注提到 4/5/10/11 月，与制冷期及脚注序号有歧义，不按月分配。舒适依据包含问卷，缺少独立天气修正和逐时指标。

- 显式欧拉步长 1 h。C[Wh/K] × ΔT/Δt = (UA + 1.2 V)(Tout − Tin) + Qsolar + Qpeople + QHVAC，热流 W，V 为 L/s，空气体积热容 1.2 J/(L·K)。按下个整点目标求有符号热量，限 ±45 kW 热功率。E[kWh] = Σ(供暖/COP热 + 制冷绝对值/COP冷 + 风机及泵 + 控制器)Δt/1000，括号内 W。
- 双方初末均为 23°C，基线全天控温。试验仅占用及到岗前一小时、日末恢复至目标，另计控制器 25 W。室外温度均值 8°C、振幅 6 K，15 时达峰。8–18 时 20 人，通风每人 10 L/s，每日 7200 m³。21–25°C 外偏差按占用时段端点梯形累加，两者均 0 K·h；假设 RH 50%、CO₂ 800 ppm，未求解湿度、渗透、潜热、短时波动和二氧化碳守恒。
- 基线 40.12、控制 36.65 kWh。均温调至 30°C 时仅省 0.79%。无被动负荷的极端对照中控制器反增 10%。围护结构热损失提高或设备过小时舒适不合格，节约率留空。Cooma 或 Tumut 移植需同类围护、通风、电表、除霜和逐时天气，不能用东京年比例替换。

## 3 · 节水方案会多用多少电？

**相同 IT 用电 + 干湿球温度 → 改变最终排热路径 → 高热情景湿冷比干冷少用 102 kWh，多取水 1.922 m³。**

**Identical IT work + dry/wet bulb temperatures → change final heat rejection → hot wet tower uses 102 kWh less electricity and withdraws 1.922 m³ more than dry cooling.** Closed primary loops can still reject heat through wet equipment. These are assumed technologies, never site ratings.

每组固定一小时 1000 kWh IT 及相同服务。技术表五列依次为基准 PUE、每 K 干球增量、每 K 湿球增量、蒸发排热比例、独立清洗等服务用水 m³。PUE = 基准 + 干球斜率 × (干球−26) + 湿球斜率 × (湿球−17)。dry 为显热干排，evaporative 为湿塔，closed_hybrid 为闭式一次回路加干湿混合末端。附属电量已计入 PUE，不再加泵扇功耗。只在设定范围内测试。

- 电量 Efac = PUE × EIT。假设电最终转热，Qreject ≈ Efac − 外供热 − 储热变化，均按 kWh_th，后两项设为 0。MWth = Qreject / 时长 / 1000。可回收热下界为零，上界取排热的 30% 与同时用热 250 kWh_th 的较小值。没有温度品位、输送损失和热用户证据，不抵扣。
- 蒸发 m³ = Qreject × 蒸发比例 × 3600 kJ/kWh ÷ 2430 kJ/kg ÷ 1000 kg/m³。飘水量取蒸发量的 0.2%，排污 = 蒸发量/(浓缩倍数−1) − 飘水。水箱稳态。独立服务用水假设全量同流域退回。取水 = 蒸发 + 飘水 + 排污 + 服务水，耗水 = 蒸发 + 飘水，排水 = 排污 + 服务水。WUE 分别用取水和耗水 L 除以 IT kWh。
- 高热干湿球 44/29°C、电网因子 0.65，干/湿/混合方案用电 1318/1216/1262 kWh，排放 856.7/790.4/820.3 kgCO₂e，取水 0.020/1.942/0.902 m³，耗水 0/1.444/0.656 m³。假定可取水 1 m³ 时湿塔超限。温带 26/17°C、因子 0.4，对应用电 1210/1120/1160 kWh，取水 0.020/1.790/0.832 m³，假设限额 2 m³。两地不相减。
- 湿球升 5 K、PUE 下调 0.04、浓缩倍数 4→2、蒸发份额下调三成、低碳因子分别试算。降低浓缩倍数会增加排污与补水。再生水水质、排水盐度、淡化上游电量和浓盐水未知。沙特 4260 亿 L/年预测与 2.2 GW 规划不作校准。印度年份冲突、南非 580 MW 规划与年电量、34000 kL 取耗水边界分开保留。
