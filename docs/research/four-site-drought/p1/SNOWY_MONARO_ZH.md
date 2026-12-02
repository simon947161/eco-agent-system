# Snowy Monaro 城镇与 Kosciuszko 国家公园日对照

以 Snowy Monaro Regional Emergency Management Plan 的 17 个城镇与村落及 5 个高山村落为名录，另选 5 个可公开定位的园内地名。地名册中的人口中心优先，其次为 gazetted locality 代表点。Charlotte Pass 使用官方单数拼写。坐标代表附近网格，个别 locality 代表点可能偏离居民区中心。[区域规划第 6 页](https://www.snowymonaro.nsw.gov.au/files/assets/public/v/1/emergencies-and-disasters/lemc/snowy-monaro-emplan-redacted_1.pdf#page=6)

经纬度取自 [Geoscience Australia 全国地名册](https://services.ga.gov.au/gis/rest/services/Composite_Gazetteer_of_Australia/MapServer/0)。行政区归属与园区归属分别在 [NSW 行政区](https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_Administrative_Boundaries/MapServer/1) 和 [NSW NPWS Estate N0018](https://mapprod3.environment.nsw.gov.au/arcgis/rest/services/EDP/Estate/MapServer/0) 的完整多边形上计算，保留孔洞。网页轮廓以 0.001° 容差简化。地理文件保留地名编号、查询和原始响应 SHA-256。NSW 边界及保护地资料鸣谢 State of NSW、Spatial Services 和 NSW 环境部门。

日任务先读取当批原四地 SILO 完整日，再从相同十个官方 NetCDF 文件读取扩展区域格点。逐变量保留原打包值、填值、有效域、换算和版本 ETag。新日期必须落在已闭合观测窗，且距当前界限不超过 14 日。ERA5 通过 Open-Meteo 分组请求相同日期之前的 13 个 UTC 日，包括当日。最近共同日要求全部 27 个点在 ERA5 均有降水和短草参考蒸散；其他指标可以缺测。另保留 0–100 cm 土壤体积含水量、新降雪量。共同日仍需逐项检查 SILO 缺测。两源日界不同，ERA5 日最大 VPD 与 SILO 日 VPD 定义有别。失败时保留上一有效批次和原取数时间并标记 retained。仅用公开许可的天气资料。SILO 为 Queensland Government CC BY 4.0，ERA5 为经 Open-Meteo 提供的 Copernicus 再分析；单点可共享网格。[SILO](https://www.longpaddock.qld.gov.au/silo/) · [ERA5 接口及数据口径](https://open-meteo.com/en/docs/historical-weather-api)

降水减参考蒸散为气象水分收支指标。根区土壤含水量及新降雪为粗网格模型量，均无坡向、林冠或泥炭沼泽水位的局地观测约束。雪深、融雪径流、泥炭水位、林冠死亡、火后更新、杂草和物种状况需要现场调查或独立数据。北端、西侧、不同海拔坡向及远离代表点的园内地带仍有覆盖缺口。NPWS 生态健康监测提供独立的有调查日期的生态参照。[NPWS Kosciuszko 生态健康报告](https://www.environment.nsw.gov.au/topics/parks-reserves-and-protected-areas/npws-conservation/ecological-health-performance-scorecards/kosciuszko-national-park-scorecard)

## 运行与复核

从本目录运行，使用四地 P1 已有 Python 环境（h5py、numpy）。提交数据时仅更新数据分支原研究目录下的 `snowy-monaro-daily.json`。校验脚本需在启用断言的默认 Python 模式执行。

```text
python regional_geography.py <原始公开图层缓存目录> regional-geography.json
python regional_daily.py --silo <数据目录>/silo-daily.json --output <数据目录>/snowy-monaro-daily.json
python verify_regional_daily.py <数据目录>/snowy-monaro-daily.json
```

地理名录是版本化输入，只在复核点位或边界时重新生成。ERA5 原始响应按 gzip/base64 留存；SILO 记录即原始格点整数及解码属性。针对当前范围，每个年度、每项 SILO 变量最多 15 个范围请求与 330 kB（跨年可能涉及两年）；ERA5 四个批次各限 256 kB。日资料不作植被、月旱情或生态健康评分。
