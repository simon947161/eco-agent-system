# 来源、测点和离线复核

核查日期为 2026-12-02。[预登记提交](https://github.com/simon947161/eco-agent-system/commit/da7bebdca882541089a1f13d238891af793cda8b) 先于本轮数值复算。既有表 4 的五组数及交叉核验沿用 [#202 固定版本](https://github.com/simon947161/eco-agent-system/tree/cb432b8c57310a0b44a2f9c94a79dafa022d75a2/docs/tasks/climateos_heat_001/site_heat_cold/evidence_pilot/fifth)。

## Old Caz 的档案链

| 原件与定位 | 查到什么 | 还缺什么 |
|---|---|---|
| CEC，合同 PIR-19-005，CEC-500-2025-001。出版页、终期报告印刷页 16、18、21（PDF 页 24、26、29） | 图 15 有锅炉余热经金属及塑料换热器预热清洗用水的路径。图 18 有储罐、回流、温度及流量显示。表 4 前的文字确认自动写 CSV 并用 Excel 画趋势；表中五行只有工况、温压及性能。公开出版页列出的下载项为终期报告。 | 表行与运行编号、控制器文件名、时间戳、时区、采样周期及跨记录器对时；罐后清洗工步的净取水。[出版页](https://www.energy.ca.gov/publications/2025/demonstrating-replicable-innovative-large-scale-heat-recovery-industrial-sector) · [表 4](https://www.energy.ca.gov/sites/default/files/2025-01/CEC-500-2025-001.pdf#page=29) |
| 终期报告印刷页 44（PDF 页 52），附录 B（PDF 页 55–57） | CEC 将《测量与验证报告》《安装与仪表计划》《场地要求及布局计划》《诊断软件报告》列为可电邮索取的交付件，公开联络为 `pubs@energy.ca.gov`。附录 B 给出换热计算方法。终期 PDF 内两项附件均是检查报告 HTML，文件名见回执。 | 未核实中间交付件的内容。仪表计划即使含表型，也仍需表 4 对应日期的热侧校准证明、参比和有效期；软件说明可查 CSV 标签；布局可定位终端流量计与储罐回流。未对外联络。[交付清单](https://www.energy.ca.gov/sites/default/files/2025-01/CEC-500-2025-001.pdf#page=52) · [计算附录](https://www.energy.ca.gov/sites/default/files/2025-01/CEC-500-2025-001.pdf#page=55) |
| CEC 公开案卷、DOE 项目 DE-SC0021902、2023 及 2024 同行评审 | 以合同号、项目号、厂名、CSV 及中间报告题名追查。州案卷确认拨款与示范目标，联邦早期资料描述研发里程碑。DOE 2024 第 13 页重现表 4 读数，第 14 页提供按月份绘制的耐久性能。 | 核查资料没有给出可配对的控制器导出、清洗端净取水和逐工步最低温度。第 14 页未标识每个试验点的厂址、设备号、测量时分或清洗过程 ID。[CEC 决议](https://efiling.energy.ca.gov/GetDocument.aspx?DocumentContentId=65602&tn=233118#page=37) · [联邦项目](https://www.sbir.gov/awards/188427) · [DOE 2023](https://www.energy.gov/sites/default/files/2023-07/bto-peer-2023-36102-high-t2m-patel.pdf) · [DOE 2024](https://www.energy.gov/sites/default/files/2024-11/bto-peer-2024-21902-high-performance-lower-cost-plastic-heat-exchangers-patel.pdf#page=13) |

**读图方法。** DOE 第 14 页原嵌 JPEG 为 858 × 387 像素。横轴标签从 2023 年 12 月至 2024 年 5 月，图中点分布在五簇横坐标。纵轴 0、40 kW 的像素行约为 337、12，以两者线性换算标记中心。颜色按图例核验；最右侧紫色同一横坐标有上下两点，两点均计入范围。约三个像素的取点差相当于 0.37 kW，报告取 ±0.4 kW 作为图读容差，现场仪表误差仍未知。没有按连线积分或将横坐标赋成控制器时间。[原图](https://www.energy.gov/sites/default/files/2024-11/bto-peer-2024-21902-high-performance-lower-cost-plastic-heat-exchangers-patel.pdf#page=14)

## Rinse Over Run 的资料范围与物理边界

- **已复算的公开读数。** 主办方基准文章 “Loading the data” 部分的首张传感器表由 `train_values.head()` 展示五行，时间每两秒递增，同过程、同对象、同管线和同工步。本文采用网页公开展示的事实及派生统计，保存了所用字段投影的 SHA-256。文章另有其他过程的浊度标签、图及聚合特征，没有与过程 20001 的测点拼接。[公开文章与样本](https://blog.drivendata.org/blog/rinse-over-run-benchmark)
- **完整产品与本次可读范围。** 赛后说明允许通过 Schneider Exchange 数字资料库继续使用训练资料，指示先建账户再添加产品。旧 `shop.exchange.se.com` 链接在本次核查时未解析；按商品号 38915 在现行目录成功打开同名产品，页面标注 Schneider Electric 发布，并提供 “Add to My Products”。产品列出五个数据集，含 **5,987,820** 条训练观测、**1,880,160** 条测试观测、**7,988** 条配方元数据、**5,021** 条训练标签及 **2,967** 条提交格式记录。它们是目录规模；本轮实际读取的逐行传感器观测共 **5** 条。获奖代码的 MIT 许可单列。本轮没有注册、领取或再发布完整训练包。[现行商品页](https://exchange.se.com/develop/products/38915/prediction-of-cleaning-production-equipment) · [赛后获取说明及条款](https://www.drivendata.org/competitions/56/predict-cleaning-time-series/page/139/) · [获奖代码](https://github.com/drivendataorg/rinse-over-run)
- **源侧。** `return_temperature` 为回水温度，单位 °C；`return_flow` 为清洗回水总管流量，单位 L/h。正回流、`return_drain` 开且回酸、回碱、回收阀均闭，仅定位候选排水。还需有与清洗热负荷连通的可回收支路、正向校准流量以及温度到达交付端后的下界，才能判定合格余热。回收水罐温度用于同钟温差比较，不代替工步要求。[字段定义](https://www.drivendata.org/competitions/56/predict-cleaning-time-series/page/125/)
- **清洗端。** `supply_flow` 是进入管线的流体总流量，题面在该字段下未注明单位。洁净水供阀和其他供阀分别标识路由；预冲洗可以取回收水。未用供回流量相减，也未把供阀关闭期间的净取水填成零。待补给水流量单位与校准、补水及分支库存、取水端计量、工步交付温度。供回侧阀同时开放只说明在同一时刻处于该状态，两端水团之间的水力延迟未知。[题面、五个工步与字段](https://www.drivendata.org/competitions/56/predict-cleaning-time-series/page/125/)
- **配方和范围。** 现场配方可设置各阶段的温度、流量和时长。主办方说明此次发布的配方元数据以 1 指明预期工步；论坛确认补发的是预期工步表。公开资料未列出本批的最低交付温度、温度保证位置及其有效期。赛题目标是末次冲洗浊度与流量的乘积汇总。主办方将来源描述为 Schneider 的历史工业传感器记录，所查原件未给可排重的现场名称。[配方讨论与主办方澄清](https://community.drivendata.org/t/data-not-starting-with-the-pre-rinse/3018) · [主办方结果说明](https://blog.drivendata.org/blog/sustainable-industry-rinse-over-run-winners)

## 如何从原件复算

保存 [CEC PDF](https://www.energy.ca.gov/sites/default/files/2025-01/CEC-500-2025-001.pdf)、[DOE 2024 PDF](https://www.energy.gov/sites/default/files/2024-11/bto-peer-2024-21902-high-performance-lower-cost-plastic-heat-exchangers-patel.pdf) 与[公开基准文章 HTML](https://blog.drivendata.org/blog/rinse-over-run-benchmark) 至本地。第三份请保存网页 HTML 原文，包含已渲染为 HTML 表格的五条观测。进入此目录后运行下列两条命令，路径替换为本地原件。测试环境为 Python 3.12.14、lxml 6.1.1、pypdf 6.21.4、Pillow 13.0.0。程序只读本地文件。

```sh
python replay.py /path/to/cec.pdf /path/to/doe.pdf /path/to/benchmark.html --check
python check_boundaries.py /path/to/benchmark.html
```

去掉 `--check` 可输出新生成的 JSON，与[版本化回执](receipt.json)比较。两份 PDF 按整件 SHA-256 固定，文章按实际使用的列、顺序和原始文本计算指纹，网站改导航不会误报样本变化。四个区间的水量也可直接从回执核算：相邻两个回流读数的均值乘以 2/3600 得到升数，对四项求和。保留小数供机器重放，计量准确度未由小数位数确定。

**复核结果。** 两份 PDF 版本、交付清单、图中四色取点与五行文章投影均核对通过。控制试验在实测行副本上改变一个条件，验证双回流出口或供水阀混开、泵停止、缺一个采样间隔、负回流、时间重复、跨管线或字段缺失均不会产生虚假的可积分排水或洁净水供给。控制试验不计入现场观测。上一轮五项测试以及核对三个来源原件的检查亦通过。
