# 来源、测点与离线核验

## HW-04 的出处与窗口

| 同厂一手来源 | 核到的字段与限制 |
|---|---|
| Sondre Vhile, NTNU, 2025，[论文档案](https://nva.sikt.no/registration/0199c7fb0bd9-07065dee-9951-4d9b-a61c-711bd9604b01) | 图 6.6 的 HW-04 位于后加储罐上游。§6.2.1 记录临时测量储罐入口，正文概述约 22–47 °C，图 6.7 有 T1/T2、35 °C 假设线及延伸至 2 月的日期。表 4.2 给热侧流量计型号、标称精度及多数表用 L/h。§6.2.2 的 2024 年月热量采用固定 25 K 温差。图 6.8 是根据温度计算的日热量。§6.2.3 写 CIP 供水最高 95 °C，§6.3 的同期测温点是巴氏机和再加热器。档案只有一份 PDF。 |
| William Flood, NTNU, 2026，[论文与压缩附件](https://nva.sikt.no/registration/01a066118f67-887a7769-13c5-410d-974c-44bfc015296a) | §4.7.1、图 5 和 11 记录 2025-12-17 至 2026-01-13 的 CIP 明沟与工艺排水管。§5.3.2 图 12 为 2026-01-05 取水累计曲线，图 13 为 01-02 至 01-15 日量。作者明确排水流量未直接测量。ZIP 内为八页附录 PDF 加 macOS 元数据。第 5–7 页代码截图出现 `CSV_Black_pipe_Process.csv` 和 `CSV_Open_Drain_CIP.csv` 两个文件名；原始 CSV 未包含在该 ZIP。 |
| 2023 年两周与 2024 全年，[两周数据](https://zenodo.org/records/10497515) · [全年 v2](https://zenodo.org/records/22877098) · [封存清单](../roros/source/manifest.json) | 本轮复用 #200 的原档和校验，逐行读取两个热水表的 mdot_drain 及其派生功率；同表有净取用 mdot_tank、mdot_CIP。全年表 02 为按流量和假定温差生成的 kW。图 6.7 所示期间在三张公开表中均无交集。 |
| [ENOUGH 示范报告 §5、图 4](https://enough-emissions.eu/wp-content/uploads/2026/02/Report-on-Dairy-Demonstrators.pdf#page=11) · [同厂会议海报](https://hthp-symposium.org/media/2387/132_poster_ntnu_energy-flows-and-heat-recovery-in-a-norwegian-co-dairy-utility-system.pdf) | 报告记载现场用独立仪器比对，数据管道纠正过单位及方向。未见 HW-04 带日期的参比点和校正结果。海报说明有分钟级监测，展示的是 2025 年 1 月月度热量。 |
| [2023 仪表研究档案](https://nva.sikt.no/registration/0198cc6f6cc5-0ed61bc2-2853-4913-b2a9-0a03fdcfabb1) · [同厂能流研究档案](https://nva.sikt.no/registration/0198cc719471-2a6f9de8-3b54-451f-944c-1890fe05b8eb) · [Dahl 余热研究](https://hdl.handle.net/11250/3096561) | 前两条公开登记未列可供复读的仪表文件。Dahl 对富余水使用假定温度。检索 NVA 的 Rørosmeieriet 厂名、HW-04、sparevannstank、Zenodo 数据版本以及清洗工步，未找到覆盖 Vhile 测温窗口的净取水与逐工步目标记录。此结论限本轮实际检查的公开来源。 |

两个 NTNU 档案的附件权利标注为挪威《著作权法》。本目录保存读数坐标、来源和算法供核验。可从各档案页下载公开附件，核对下列 SHA-256。

| 原件 | SHA-256 |
|---|---|
| Vhile 论文 PDF，图 6.7/6.8 位于 PDF 第 46/47 页，印刷页 33/34 | `3623788fd8f531ea73f00b07b536ffe93dae40f4dfe11293f4077e192b989df2` |
| Flood 论文 PDF | `b5848f1ff0d551dc2a45f39a9ab8f4113e5f7ad275d47794db54abf304d80f6d` |
| Flood 附录 ZIP | `c9204ede567679bb7b04ad7131d043116c8fd903c20bf16ff4ee3da6bf26b443` |

## 第四厂与并行筛选的资料

- Haslinger、Turewicz、Hammer、Götzl（2022），§1.3.1 将厂址定位在 NÖM Baden。§3.3.1 分别说明超过 1.5 年的温度分析和七个月的流量分析。图 9 只标日序号，正文描述研究期内两流典型温差约 12 K。本轮从图上读出的两个峰发生于不同日期。数据声明指向项目报告。[论文和数据声明](https://doi.org/10.3390/pr10061125) · [项目终期报告 §5.1、图 25](https://pure.unileoben.ac.at/ws/portalfiles/portal/29608525/SANBA_Publizierbarer_Endbericht_final.pdf#page=39)
- Franz René Wolf（2020）§5.1.1.1、图 5.2 说明四线排水、三个缓冲罐及排水温度和流量的测点，厂内记录覆盖 2018-10 至 2019-09。§7.1 和汇总表给热量与温级统计。Hammer 等与 NÖM 合作的现场报告说明 50 °C 储罐还有热水、通风及办公采暖等用途。查阅三项研究和 SANBA 公开报告，未获同钟的逐线清洗净取水、工步目标或排水表校准对照。[Wolf 原始论文](https://zenodo.org/records/14050911) · [Hammer 等现场报告 §§2–3](https://www.tugraz.at/fileadmin/user_upload/tugrazExternal/4778f047-2e50-4e9e-b72d-e5af373f95a4/files/lf/Session_G4/742_LF_Hammer.pdf)
- 也检查了丹麦工业洗衣厂的隧道式洗衣机。Bühler 等在现场采集工艺参数，给出新水注入点及洗涤段 60 °C 条件，论文公开的是流程与能量比较，未列经校准的两侧逐时取排水表。美国威斯康星能源中心的洗衣场所实测图 15 虽有秒级曲线，供水侧计量的是泵送换热回路流量。两份研究均未提供可以替 NÖM 补齐的本厂配对。[丹麦工业洗衣研究 §§2.1、3.2](https://backend.orbit.dtu.dk/ws/files/218227133/ECOS_2020_paper_312.pdf) · [威斯康星现场研究图 15](https://www.greenbuildingadvisor.com/app/uploads/2018/11/Dan-C_DWHR-COM_272-1.pdf#page=22)

## 数字怎样从原件得到

1. **Vhile 图 6.7。** 读取论文嵌入的 1190 × 590 像素原图。1 月 17 日和 2 月 3 日落在横轴 x=78、1099；15 和 50 °C 落在 y=514、21。按厂方墙钟选择 1 月 19、21、25、29 日四个示例，记录日边界内可见橙色 T2 曲线的最高、最低像素，剔除跨日边界像素。图例不与四个取样区域相交。每个纵向像素约 0.07 °C，横向像素约 24 分钟。取到的是出版图线的可见范围，未推算持续时间、开阀时刻或无流时的水温。图上的细部读数可略超出作者对全期的概述区间。
2. **Vhile 图 6.8。** 原图 1184 × 590，横轴 2025-01-18 和 02-01 在 x=124、1124，纵轴 0 和 600 kWh 在 y=505、43。两曲线各取每日折点附近的有色像素中位高度。受遮挡时向左右最多找 3 像素，否则记缺测。红、蓝用同一天集合分别加总，以蓝线为分母。纵向一像素约 1.3 kWh；线宽、折点和重合都会影响估读。图例“actual”是作者以实测温度计算的曲线。流程未独立验证传感器校准。
3. **NÖM 图 9。** [仓内原图](noem9.png) 是作者按 CC BY 4.0 发布的未修改 PNG，SHA-256 为 `f71892d2eaafeca14b7f452cd57c7fe0d20ce5cbefc3883d29fe1a04f52707e8`。图幅 3360 × 1803；0/60 °C 对应 y=1473/343，第 1/31 日对应 x=329/3145。在绘图区逐行找蓝、橙实线的最高可见色点，排除图例、网格和趋势虚线。按整度和图示日序号登记。原始记录器的间隔、历日和被压缩的峰形未知，图像横轴无法对接另一日历表。[出版社图 9](https://mdpi-res.com/processes/processes-10-01125/article_deploy/html/images/processes-10-01125-g009.png) · [图像许可](https://creativecommons.org/licenses/by/4.0/)
4. **时序判决。** [覆盖矩阵](coverage.json) 逐窗口人工登记在已核查版本中是否有该字段的可用证据。`false` 表示未达到该窗口的证据门槛。旧窗的取水、新窗的测温以及另一厂的工步目标均不作拼接。程序只在同一厂同一行五项俱全时开放事件分析。两厂的提前分钟数保留为空，未估算可用热量。判据先于读数提交。[预登记提交](https://github.com/simon947161/eco-agent-system/commit/1fdcdfef89bd8b039ee9501e40f9e0fdabe84ebb)

## 重放

在本目录用 Python 3.10+ 与 Pillow 运行。以下操作只读本地文件。可选第三条会直接从 Vhile 论文重提读点，另需 pypdf。本次使用 Pillow 13.0.0、pypdf 6.21.4。

```sh
python replay.py --check
python test_replay.py
python read_figures.py /path/to/vhile.pdf --check
```

另可在相邻 `roros` 目录运行 `python replay.py --check`、`python test_replay.py`，核验 #200 流量结论。原档随该基线的 [source 目录](../roros/source/) 提供。[本轮回执](receipt.json)
