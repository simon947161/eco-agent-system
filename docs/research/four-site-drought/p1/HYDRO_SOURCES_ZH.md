# 国家公园边缘和山谷的水文实测

首批核查日期为 2026 年 12 月 3 日（悉尼）。先查询地名点周围的澳大利亚 Geofabric 水文站及 BoM Water Data Online 雨量站，再核对实际站号、坐标、供方、变量、可用期与近期 WaterML。站号指向唯一的公开供方时，才读入该供方的观测值。园内/园外依据项目归档的完整 NPWS N0018 多边形（含孔洞），使用 BoM 测站坐标。[Geofabric 水文站](https://hosting.wsapi.cloud.bom.gov.au/arcgis/rest/services/ahgf/Geofabric_V3x_All_Products/MapServer/2) · [WDO 雨量测站范围查询](https://www.bom.gov.au/waterdata/services?service=SOS&version=2.0&request=GetFeatureOfInterest&spatialFilter=sams%3Ashape%2C-36.95%2C147.95%2C-35.23%2C148.81&observedProperty=http%3A%2F%2Fbom.gov.au%2Fwaterdata%2Fservices%2Fparameters%2FRainfall)

|区段|站号和观测位置|园界内外|首批有值变量|
|---|---|---|---|
|北端|572031 Long Plain，Peppercorn Fire Trail|园内|雨量|
|北端|572028 Upper Goobarragandra，Broken Cart Road|园内|雨量|
|北部边缘|410088 Goodradigbee River，Brindabella|园外|流量|
|北部边缘|41000261 Goobarragandra River，Mac’s Crossing|园外|雨量、流量|
|西侧边缘对照|401014 Tooma River，Pinegrove|园外|雨量、流量|
|西侧边缘对照|401012 Murray River，Biggara|园外|雨量、流量|
|南部山谷|222016 Pinch River，The Barry Way|园内|流量|
|南部山谷|222023 Snowy River，Willis|园内|雨量、流量|

KISTERS getStationList 回执含官方英文全称、坐标和 site_no。八站均为 w00077。数据归属 **© State of NSW (Department of Planning and Environment – Water)**，经 Bureau of Meteorology Water Data Online 获取；归属表所链许可为 CC BY 4.0。在 ClimateOS 中将 WaterML 转成带区间与质量标记的日值，流量原单位 cumec 与 m³/s 等价。地图上的站测流量可能由水位与流量评级曲线换算，并按日求均。电站调度、引水、汇水区面积和降雨过程均影响结果。格点、园外站和不同河流不能互相代替。[BoM 供方许可及归属](https://www.bom.gov.au/waterdata/wiski-web-public/copyright.htm) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [官方测站查询和序列接口](https://www.bom.gov.au/waterdata/services?request=getrequestinfo&service=kisters&type=queryServices)

**日界与质量。** 雨量 Rainfall / Pat2_C_B_1_DailyTot09 表示截至原时间戳 09:00（固定 UTC+10）的前 24 小时。流量 Water Course Discharge / Pat4_C_B_1_DailyMean 表示自 00:00（UTC+10）起后续 24 小时平均。仅使用已闭合区间，保留原生时间、起止点和缺测。原生 130 表示无雨，140 表示 E（代表性未知），210 表示 F（不适合发布/缺测，显示为空）。没有上报时间戳的天仍为空；无雨码与无观测有不同含义。质量码 110 属供方估计；WDO 会混合临时和经核验资料，单个值的终审状态并不总是可确定。同一资料更新日可有不同最新观测日。[WDO 质量与数据日解释](https://www.bom.gov.au/waterdata/wiski-web-public/faq.htm) · [质量码对照表](https://www.bom.gov.au/waterdata/services?service=kisters&type=queryServices&request=getQualityCodes&datasource=0&format=json)

**保留空白。** 在本次核查中，Nungar Creek 41000204 的公开日流量目录末日为 1997-02-11，Jacobs Ladder 222015 为 2003-03-31。Yarrangobilly 410010 的测站存在，SOS 可用序列目录返回零条。西部山地 Geehi Airstrip CS033 在 WDO 的供方为 Snowy Hydro，该供方使用单独许可条件。Geehi Reservoir 401560 及 Jounama 410094 存在同号多供方；本次查询到的这两站日均流量由 w00205 提供。园外 Biggara 或 Pinegrove 只代表各自河道。其余山谷、坡面与雪深也无法从这八站推演，需各自的直接资料。[Nungar 可用期](https://www.bom.gov.au/waterdata/services?service=SOS&version=2.0&request=GetDataAvailability&featureOfInterest=http%3A%2F%2Fbom.gov.au%2Fwaterdata%2Fservices%2Fstations%2F41000204) · [Jacobs Ladder 可用期](https://www.bom.gov.au/waterdata/services?service=SOS&version=2.0&request=GetDataAvailability&featureOfInterest=http%3A%2F%2Fbom.gov.au%2Fwaterdata%2Fservices%2Fstations%2F222015) · [Yarrangobilly 可用序列](https://www.bom.gov.au/waterdata/services?service=SOS&version=2.0&request=GetDataAvailability&featureOfInterest=http%3A%2F%2Fbom.gov.au%2Fwaterdata%2Fservices%2Fstations%2F410010)

**复算。** 每日处理从 AEST 当前日回溯十天并允许当日已闭合的区间。正常批次获取一次元数据与十二份 WaterML，每个响应上限 96 kB；失败的站或变量单列，总量不以零代替。每个下载成功的响应保留 gzip/base64、原字节 SHA-256、字节数和完整 URL。用 `park_hydro.verify(hydro_batch)` 可从归档还原原生限定码和测值。使用 `python hydro_tests.py <单独的hydro批次.json>` 复核，测试另检查伪造测值、重复供方、日界与缺测。
