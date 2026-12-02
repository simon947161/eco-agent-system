# 雨量站观测来源与口径

本扩展将 BoM 雨量站单独制图。公开传输渠道是 Queensland Government SILO 的站点镜像，站点号以 BoM 六位编号展示。SILO 对站点缺测日可作插补，因此只将雨量字段的来源码 **0**（BoM 供应的官方观测）计作实测。来源码 15 表示拆分多日累计，25 表示当日网格插值，两者均留空。值 0.0 mm 且来源码 0 是有效观测。此码表示数据来源，不能据以判定仪器质量控制已全部完成。地图显示在仪器位置，山顶、谷底与同名城镇的海拔和降水差异可以很大。站点可能参与同日 SILO 网格插值；两者不构成独立验证。[官方来源码及空间插值说明](https://www.longpaddock.qld.gov.au/silo/about/about-data/) · [官方站表，含坐标、海拔](https://www.longpaddock.qld.gov.au/cgi-bin/silo/PatchedPointDataset.php?format=near&station=72141&radius=120)

BoM 将日雨量定义为名义上在当地钟表时间 09:00 截止的前一观测日总降水，可能含雪的水当量。站点时制和历史做法可有差异。使用原始日期标签和当地日界说明，镜像未给出逐次实际读表时间。该序列的单位为 mm，不能作厘米雪深或 UTC 自然日雨量解释。本程序在每日审阅中取截至前一东部标准日期的十个日标签。[BoM 雨量观测日说明](https://www.bom.gov.au/climate/cdo/about/about-rain-data.shtml)

| BoM 站号 | 雨量仪名称 | 经度，纬度 | 海拔 m | 2026-11-23 至 12-02 源码 0 天数 |
| --- | --- | --- | ---: | ---: |
| 072161 | Cabramurra SMHEA AWS | 148.3779, −35.9371 | 1,482.4 | 10 |
| 072162 | Khancoban AWS | 148.1405, −36.2304 | 339.3 | 10 |
| 072043 | Tumbarumba Post Office | 148.0122, −35.7780 | 645 | 6 |
| 071041 | Thredbo Village | 148.3038, −36.5031 | 1,380 | 10 |
| 071032 | Thredbo AWS | 148.2859, −36.4917 | 1,957 | 10 |
| 072150 | Wagga Wagga AMO | 147.4575, −35.1583 | 212 | 10 |

Cabramurra 位于北部高原，Khancoban 和 Tumbarumba 为西侧山麓参照；靠近这些站点不能据此宣称覆盖整个园区北端、西缘。另查了 Yarrangobilly Caves（072141）、Kiandra Chalet（071010）、Island Bend（071031）、Guthega Power Station（071034）及旧 Perisher Valley Ski Centre（071072），五者在此十日的雨量来源码全部为 25。各自在本次站点雨量层留空。这里对旧 Perisher 站的结论不适用于独立编号的 Perisher Valley AWS（071075）。Wagga Wagga AMO 的坐标对应机场站，与原四地 Wagga Wagga 城镇代表点分别绘制。[BoM 站点资料目录](https://www.bom.gov.au/climate/data/stations/) · [071 区首批镜像](https://silo-open-data.s3.ap-southeast-2.amazonaws.com/Official/PPD_mirror/71_20261202_20250202.zip) · [072 区首批镜像](https://silo-open-data.s3.ap-southeast-2.amazonaws.com/Official/PPD_mirror/72_20261202_20250202.zip)

## 每日复核

Tantangara 工地和 Lobs Hole 山谷均有 FGJV 管理的自动雨量仪。Snowy Hydro 的公开环境报告说明了站主、位置和观测方式，展示的是月雨量图。本次没有核实可重用的逐日公开仪表数据和准确站址，因此不以图上月量或 Cabramurra 替代，也不给这两处画实测点。[Snowy Hydro 环境水报告，第 7 页](https://www.snowyhydro.com.au/wp-content/uploads/2026/06/Environmental_Groundwater_Report_Novmber_2025-February_2026.pdf#page=7)

从官方 AWS 镜像选择截至运行时已发布的两个分区压缩档，在十日窗口横跨月更新基准时向前追溯锚点再按版本叠加。固定宽度记录保留站号、年月日、雨量原字段及来源码。保存下载网址、版本 ETag、文件哈希与每个入选站的解压成员哈希。每站逐日区分原始零值、有插补码及镜像缺行。站点身份及锚点、同站同日唯一性、数据大小、包完整性及实际测得值的非负有限性必须通过校验。分区失败只产生相应的资料缺口。本研究提取和筛选了站点数据；SILO 许可为 CC BY 4.0，署名 Queensland Government SILO，原始观测由 Bureau of Meteorology 提供。未使用 BoM 默认限个人使用的实时 FTP 产品。[镜像文档](https://www.longpaddock.qld.gov.au/silo/about/mirror-data/) · [官方再分发许可](https://www.longpaddock.qld.gov.au/silo/about/access-data/) · [BoM FTP 条款](https://www.bom.gov.au/catalogue/anon-ftp.shtml)
