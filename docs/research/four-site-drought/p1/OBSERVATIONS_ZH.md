# 四地、Snowy Monaro 与 Kosciuszko 的实测追索

地图复用原四地与区域的两份 SILO/ERA5 日账。公开仪器观测另存 `docs/research/four-site-drought/park-observations.json`，包含实际站址、测量时间、单位、原生质量标记、实测来源和未通过准入的资料。地图上的原四地高山点为维多利亚州 Dinner Plain。Snowy Monaro 行政区、Kosciuszko 园界与河区分别判定。

## 如何判断一次事件

1. 选一个地点和网格日期，查看原四地或区域回执的 SILO 降水、ERA5 降水和根区土壤水分。查看坐标、数据日期与网格尺度，保留两源不同的日界。原四地的 ERA5 土壤日值只在原始输入指纹与四地 SILO 对照批一致时显示。
2. 从地点详情跳到邻近实测站。核对两点的实际距离、各自河区和行政区，再选雨量、流量或雪深，查看观测日界、单位、缺测与质量。日期筛选仅对齐原记录的日期标签，雨量终点和流量积分窗仍须分别复核。站点雨量可能本来就用于 SILO 网格插值。
3. 流量站记录反映上游集水区的综合响应。单个天气代表点与邻近测站间仅显示空间距离；因果归属还需要实际汇水连接、流域面雨量、融雪、河道传播、库坝运行及事件前后的流量证据。原 P1 的 Tumut 换站反号案例可供比对。
4. 新降雪、积雪深度、流量和河水位各有不同单位与观测含义。水分压力仅提示可能需要现场复核的地方。林冠、物种、土壤入渗和湿地水位仍须有独立生态证据。

## 复跑首批与每日审阅

在本目录以 Python 运行。原四地、原区域日批和 P1 归档均有各自的日期/质量协议。每日实测采集使用公开输入，不依赖 DELL-DORA，也不接入周植被或月干旱摘要。

```text
python park_observations.py <数据分支目录>/park-observations.json
python park_observations.py --verify <数据分支目录>/park-observations.json
python -m unittest test_park_rain test_park_observations snow_test
python hydro_tests.py <数据分支目录>/park-observations.json
```

日任务回写前按原文件 blob SHA 做条件检查。若来源服务失败，标出对应错误，留存可验证的旧测量时间；无法证实新值时不填零。网页独立读取各批次，在线回执暂不可读时显示有日期的归档及状态。湿度、流量和降雪的未测区均不补插实测点。

点位/边界变更时单独运行 `trace_geography.py <缓存目录> trace-geography.json --observations <实测回执>`。缓存目录中的 `park.geojson` 和 `lga.geojson` 应对应区域地理名录所载 SHA-256。该脚本以完整多边形判断园界和行政区；按原站坐标查询 BoM Geofabric 的河区，留存查询与回包指纹。河区与局部汇水区、沿河上下游的含义不同。[BoM Geofabric](https://www.bom.gov.au/water/geofabric/)

来源说明见 [气象雨量站](RAIN_SOURCES_ZH.md)、[水文站与原始 WaterML](HYDRO_SOURCES_ZH.md) 和 [雪深来源调查](SNOW_SOURCES_ZH.md)。
