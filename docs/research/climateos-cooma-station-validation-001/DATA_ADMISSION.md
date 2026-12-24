# 数据准入决定 · 仅通过覆盖审计

[BoM CDO](https://www.bom.gov.au/climate/data/index.shtml) 及[版权条款](https://www.bom.gov.au/copyright)未作为批量提取或再分发授权。没有自动抓取 CDO 观测。采用 [NOAA NODD GHCN-D](https://registry.opendata.aws/noaa-ghcn/) 明示 CC0-1.0 的分站产品，2026-12-24 访问。数据提供方 NOAA，原始观测源 Australian Bureau of Meteorology。派生统计由本项目计算，无 NOAA 或 BoM 背书。该权利判断仅适用于该分发渠道。仅提交方法、元数据与覆盖统计，不上传原始序列。

[元素和标记定义](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt)。每行站号、YYYYMMDD、元素、整数、MFLAG、QFLAG、SFLAG、观测时间。仅 SFLAG 小写 a（BoM），测量与质控标记均空。空 QC 仅代表未被该筛查标错。I 内部一致性、L 多日时长、R 滞后范围、S 空间一致性异常均排除，逐项数量见 coverage.json。拒绝非数字、错站、无效日期和重复键。−9999、负雨量、温度倒置、未配对、痕量标记或不明来源不算有效日。独立多日元素 MDPR、DAPR、MDTX、MDTN 等不作为单日值，不拆分、不补零。TMAX/TMIN 为十分之一摄氏度，PRCP 为十分之一毫米。无合格日均温序列，预定使用两极值中点，与 ERA5 日均不同。

按[BoM 日界说明](https://www.bom.gov.au/climate/extremes/about_climate_extremes_tables.shtml)，降水和最低温通常在标签日当地 09 时结束，最高温从该时刻开始。沿用档案标签，未验证每条历史记录的实际时刻，不推定 UTC 同步。缺一天即整月不足。coverage.csv 的 complete 只表示三要素日历覆盖，base_n 为同站同月完整基准年数，reason 优先标缺日，再区分基准与不支持。未解决站史问题只可能进一步限制准入。

两站均无 36 年支持的日历月。按预注册，不选定实验站、不生成临界值、不启动 ERA5。最小解阻证据是同一真实站经授权、带质控和站史的更完整档案，至少一个日历月具有 36 个完整基准年及可判别验证月，完整验收须全部 12 个月和 120 个合资格验证月。不得拿两站互补或更换基准。
