# 园内雪深与雨量归档核查

2026 年 12 月 3 日（悉尼）首批核查。雪季运行频率、网页检查时间和每条观测时间分别记录。日审阅中的雪深空白表示当前没有可归档的站点数值。

| 资料 | 空间与频率 | 首批处理 |
| --- | --- | --- |
| Snowy Hydro 的 Deep Creek、Three Mile Dam、Spencers Creek 人工雪线 | 分别位于 Cabramurra 至 Khancoban 之间、Mt Selwyn 附近、Perisher 至 Charlotte Pass 之间。每条雪线含多个取样点，冬季按运行需要取样。Spencers Creek 雪线代表位置 36.425°S、148.348°E | 官方图表中最近带数值的日期分别为 2026-09-10、2026-09-10、2026-09-24。原日期字段受检，未补缺失日。官网版权页脚保留权利；数据所有人另为完整研究记录提供协议，当次未核实雪线数值在公开数据分支上的重发布许可。地图可链接官网，运算不复制深度序列。 |
| Spencers (Research) 00003 | Spencers Creek 流域的另一实验性日雪深传感器 | 官方提供图形。PDF 出图日期及横轴窗口不足以确定最后逐条观测时间。人工雪线坐标不能确定该仪器位置。 |
| AMRF / AMON | Geehi（SLK，Schlinks Pass 附近，季节性传回）、Aqueduct（PER）、Cruiser（TBO）、Wrights（CHA）。AMON 设备包括雪深探头、雨量等 | 公开站表和展示可查。提供方请研究者联系团队取得可下载资料。未取得这些站逐项明确的雪深再发布许可、原始质量码与可核验的日期值组合。另按 CC BY 4.0 发布的 Aqueduct OzFlux L3 数据实际变量表包含雨量，缺少雪深。 |
| NOAA GHCN-Daily 局部名录 | 矩形 35.30–37.15°S、147.90–148.85°E，含园外邻区。按澳大利亚站号 AS、经纬度和变量筛选 | 123 个不同站号、475 条站点–变量清单；0 条 SNWD（雪深），0 条 SNOW（降雪量）。这是目录筛查，受名录及空间范围限制。未拿温度或降水推算雪深。 |

Snowy Hydro 的模块每批只请求一次当前及上一日历年的公开图表响应，最多 750 kB，同时记录哈希。只保留三个既有地名最近带有限非负值的来源日期，未公布源时区偏移，保留日期精度。首批 208,789 字节，SHA-256 为 `74c6a1552eacc3c8b9e884f0569f2e13a823b159a3b005c0cdfe07da69f3b06f`。该指纹属于当时完整响应（其中含其他逐日项目）；以后同一年响应可能改变。水文局的 Water Regulations 名录也将 Snowy Hydro 的使用许可列为须向机构核实。ERA5 新降雪、水当量和地面积雪厚度分别对应不同物理量。

[人工雪线官方图表](https://www.snowyhydro.com.au/generation/live-data/snow-depths/) · [三条雪线的地理说明](https://www.snowyhydro.com.au/wp-content/uploads/2020/09/SH_53249_Snowy_Hydro_Newsletter_Sept2020_FA2web-compressed.pdf#page=11) · [2026／2025 图表公开输入](https://www.snowyhydro.com.au/wp-content/themes/snowyhydro/inc/getData.php?yearA=2026&yearB=2025) · [00003 实验图](https://www.snowyhydro.com.au/wp-content/uploads/pdfs/watrel/00003SD.pdf) · [Snowy Hydro 研究者对雪线和数据可用性的说明](https://doi.org/10.1071/ES24024) · [Water Regulations 许可状态](https://www.bom.gov.au/water/regulations/report.php?personid=205) · [BoM 对雪深观测的说明](https://www.bom.gov.au/news-and-media/where-is-the-snow) · [AMRF 站表](https://www.amrf.org.au/amrf-sites/) · [GHCN-Daily 变量名录](https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-inventory.txt)

## Aqueduct Snow Gum 雨量仪历史对照

Hovenden, M., Nicotra, A., Rose Dawson, H. & Brown, Z. (2025). *Aqueduct SnowGum Flux Data Collection*, v1.0, TERN, DOI 10.25901/a32x-6q10，CC BY 4.0。ClimateOS 计算了 48 个半小时原测的日合计。鸣谢 AMRF、ANU、UTAS、TERN Ecosystem Processes、OzFlux 和澳大利亚 NCRIS。发布文件 2026_v3 / L3 标识 AU-Sno，CS701 雨量仪，−36.375649°、148.435850°，海拔 1600 m。

L3 文件止于 2026-06-04 08:30，雨量覆盖率元数据为 44%。对全部 42,497 个质量码按 48 个半小时一组检查，最近全部通过 QC=0 的完整本地日为 **2026-04-29**。同批 48 个有效非负雨量和都有对应的源时刻，从 4 月 29 日 00:30 到 4 月 30 日 00:00，当日累计 **0.0 mm**。日界按当地标准日，此日期处于 AEST。这个有记录的零值与其他站点无资料不同。此为冻结归档历史值；当前日雨量仍空缺。

附带样本 `snow-tern-aqueduct-rain.ascii.gz` 解压为 2,479 字节，原始 OPeNDAP 文本 SHA-256 为 `e2a3ab2b5a522395b2705d6131396f49838a07bf6fd3319c23670f2f24f5f699`。每日只从版本化小样本复算历史对照，首次取数和后续回读可使用下方固定输入。半小时步长、截至时刻、数组索引、地名坐标和每个 QC 值均可复核。L4–L6 可能填补缺测，未用于本站实测值。

[数据集与许可](https://portal.tern.org.au/metadata/90a5399e-493b-4867-ad89-2429348f7618) · [固定 L3 文件和元数据](https://dap.tern.org.au/thredds/dodsC/ecosystem_process/ozflux/SnowGum/2026_v3/L3/default/SnowGum_20240101T0030_to_20260604T0830_L3.nc.das) · [完整变量表](https://dap.tern.org.au/thredds/dodsC/ecosystem_process/ozflux/SnowGum/2026_v3/L3/default/SnowGum_20240101T0030_to_20260604T0830_L3.nc.dds) · [冻结日逐半小时原始输入](https://dap.tern.org.au/thredds/dodsC/ecosystem_process/ozflux/SnowGum/2026_v3/L3/default/SnowGum_20240101T0030_to_20260604T0830_L3.nc.ascii?time%5B40752:1:40799%5D,latitude,longitude,Precip.Precip%5B40752:1:40799%5D%5B0%5D%5B0%5D,Precip_QCFlag.Precip_QCFlag%5B40752:1:40799%5D%5B0%5D%5B0%5D)
