# 真实工业冷热证据试点｜Founder 审阅入口

问题是：生产计划和两端负荷时序改变后，什么证据足以支持增加热泵、直接回收或跨班储热？本次选取两个各自完整的证据窗口，各回答一个子问题。

| 证据 | 复算结果 | 对决定的影响 |
|---|---|---|
| Hardwick，澳大利亚，两期项目方运行摘要 | 年化源侧热量按报告热功率和年化小时数重建，从 6978.192 降到 4653.376 MWh。对称分解中，时数项占降幅约 62.5%。 | 扩容测算先复核实际班次和运行时数。同期供货、设定值和季节覆盖均有变化，不能把 62.5% 当作干旱的因果贡献。 |
| 挪威鱼加工厂，2021 年 1 月连续 240 个小时 | 按制冷系统 1 的电功率排序，最高和最低各 60 小时，电锅炉平均功率分别为 22.82 和 217.53 kW。 | 先查电锅炉何时运行，再检验是否有合适温级的热可供储存。这些记录能帮助定位测量时段；系统电功率不能直接换成可收集的热。 |

Hardwick 第二期节气分项加总比发布总量多 8 GJ/年，原值及差异均保留。两场地均缺同一产量、冷库温度、热水质量/温级与交付时间下的三方案对照。真实储热增量、年度净碳、全厂峰值影响及投资回报均为 DATA_NOT_READY。下一份数据应同步覆盖热侧温度/流量、用户实际取水、储罐温度/容量、生产班表，以及原供能和新增设备的计量。污水及甲烷沿用 #191 的分账与实测门槛；空间距离沿用原稳态适用范围，未运行 #187。

## 执行与重放
在当前目录运行以下命令，Python 3.10+，标准库即可。

```sh
python run.py
python agent/check_discovery.py
python agent/discover.py agent/example_job.json --state-dir /tmp/heat-discovery-test
python run.py --candidate-receipt agent/offline_receipt.json
```

第一条会重建并核对两份定量回执以及清洗后的逐时表。最后一条返回 REQUIRES_SOURCE_REVIEW，因为样例是虚构的候选。实际候选命中已验收的 DOI 后才复跑对应算法。陌生数据集须补许可、字段映射、计量边界和验证样例，再登记新的计算入口。相同任务与不同预算的处理、定价和组织凭据由执行说明约定。[API 运行说明](agent/API_RUNBOOK_CN.md)

## 证据索引
- [任务书](TASK.md) · [双数据集回执](receipt.json)
- [Hardwick 来源与算式](hardwick/HARDWICK_CN.md) · [逐期结果](hardwick/hardwick_result.json)
- [挪威数据出处、许可与清洗方法](fish/SOURCE.md) · [原始数据](fish/source/04_hourly_energy_data.txt) · [清洗表](fish/cleaned.csv) · [比较结果](fish/receipt.json)
- [后续时序实验与 Founder 验收报告](fish/timing/RESULTS_CN.md) · [预登记](fish/timing/PROTOCOL_CN.md) · [复算回执](fish/timing/timing_receipt.json)。控制日期与钟点后，十天内的反向关联仍在；全年日表可核对这段时间的锅炉负荷水平。
- [可用余热是否先于清洗取水](fish/thermal_lead/RESULTS_CN.md) · [同厂来源与候选记录](fish/thermal_lead/SOURCES_CN.md) · [离线覆盖回执](fish/thermal_lead/receipt.json)。原论文证实已有余热预热，公开档案在这 240 个小时中未提供可判定热源与取水先后的配对。
- [奥地利 Ennstal Milch 独立案例](ennstal/RESULTS_CN.md) · [四组公开数据、原图及读图方法](ennstal/SOURCES_CN.md) · [离线回执](ennstal/receipt.json)。同日热泵输出与 CIP I 受热可见两种局部先后顺序及同期重叠。可用余热与实际清洗净取水仍为 DATA_NOT_READY。
- [挪威 Rørosmeieriet 乳品厂独立案例](roros/RESULTS_CN.md) · [来源与仪表](roros/SOURCES_CN.md) · [流量时序图](roros/winter_flow.svg) · [离线回执](roros/receipt.json)。富余水口与两个清洗站同钟计量，观测到两种先后顺序和重叠。合格温级余热的判定仍缺热水支路实测温度。
- [HW-04 储罐入口温度追查与第四厂 NÖM Baden](grade/RESULTS_CN.md) · [数据来源与离线复算](grade/SOURCES_CN.md) · [回执](grade/receipt.json)。2025 年临时测量补上 HW-04 支路的进罐温度，第四厂有两股清洗排水的实测温度。两厂均缺测温同期的校准流量、分阶段清洗净取水与目标温度组合，合格余热时序待定。
- [Røros 冬季原表追查与第五厂 Old Caz](fifth/RESULTS_CN.md) · [原件及复核方法](fifth/SOURCES_CN.md) · [离线回执](fifth/receipt.json)。追到进罐测温文件名与同期月量；第五厂的五组实测工况证实换热器在加热清洗供水。两厂均缺与清洗工步同钟的完整记录。
- [Old Caz 控制器追查与第六候选 Rinse Over Run](sixth/RESULTS_CN.md) · [公开来源及补证清单](sixth/SOURCES_CN.md) · [离线回执](sixth/receipt.json)。定位到 Old Caz 可索取的测量与仪表报告。第六候选的八秒预冲洗窗口同时观测到供水与排水，回水约 23.8 L；两案均缺温级合格余热与终端清洗净取水的配对。
- [代理离线回执](agent/offline_receipt.json)。另筛到 [R717 热泵研究数据](https://doi.org/10.5281/zenodo.7627820)，包含两种压力条件下的表。尚未准入，不能替代任何一家工厂的同期热水计量。

本轮执行和证据重放均已完成。代理筛选与费用拦截在离线样例及模拟接口测试中验证，组织 Project 尚待小额在线联测。试点未产生组织 API 调用，不含全系统迁移、自动合并或现场控制。
