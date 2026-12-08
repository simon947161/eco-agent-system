# 数据准入矩阵

**0 个独立根区目标获准；DATA_NOT_READY。** 条目存在、页面公开、免费访问分别不等于科学准入或再分发许可。NULL/UNKNOWN 表示没有证据，不能用默认值补齐。完整字段和逐站缺口见规范JSON。

## 四地筛查

|代表点|本次候选与判断|
|---|---|
|Dinner Plain|Victoria公开列表仅4个候选名称，未找到本站固定根区实测；不证明全区域不存在。高山雪/冻土及森林支持未解决。|
|Batlow|OzNet A1等Adelong历史剖面最接近端点；Farming Forecaster的Adelong是另一站，不能混同。|
|Tumut|Adelong A3/A4/A5只是区域候选；需地形、管理和站点代表性核查，不能当Tumut观测。|
|Wagga Wagga|OzNet K14/K12/K11/K8、FF Harefield/Kyeamba等区域候选；代表点本身曾判为建成区，不能当牧场。|
|Cooma（可选）|仅列OzNet M1历史站；不加入四地主线，不假定与其他站连通。|

## 来源角色、权利和独立性

|来源/版本|拟议角色与支持|权利|主要阻断|
|---|---|---|---|
|[OZNET](https://www.oznet.org.au/mdbdata/mdbdata.html) — network documentation 2008-05-13; live archive map inspected 2026-12-08|primary_target_candidate; Selected stations 0-30/30-60/60-90 cm; point-scale profile; old 30min instantaneous, new 20min average; AEST UTC+10|Citation requested; explicit reuse/redistribution licence NOT_ESTABLISHED|Rights, exact files/years/bytes, per-layer coverage and flags, calibration provenance, land management, issue-time availability|
|[FF](https://farmingforecaster.com.au/RegionSelector) — unversioned live HTML 2026-12-08|regional_candidate; not primary endpoint; Site-specific depth points; percentage relative to local wet/dry calibration, not theta; displayed depths only|Public display; explicit export/reuse licence NOT_ESTABLISHED|Rights; raw volumetric calibration; 0-90cm support absent in inspected displays; history/QC and management|
|[COSMOZ](https://portal.tern.org.au/metadata/TERN/3567cff4-4a73-439e-a1b4-d30caf3c8959) — TERN collection 1.0 DOI 10.25901/5e7ab81af0394; station API snapshot 2026-12-08|independent support sensitivity only; Hourly; footprint about30ha; effective depth typically10-30cm and dynamic, not fixed0-90cm|CC BY 4.0, collection record verified|Fixed-depth mismatch; sample QC/history uninspected; L4 temporal availability; land-cover changes|
|[SILO](https://www.longpaddock.qld.gov.au/silo/about/) — live documentation; reuse PR206 c710f0ac|common meteorological forcing candidate; Daily climate 1889-present, 0.05deg grid; no soil moisture; variable-specific observing days|CC BY 4.0 verified|Exact frozen subset and bytes, issue-time archive, source codes and daily alignment|
|[BOM_AWRA](https://awo.bom.gov.au/about) — AWRA-L v7 documentation linked by official Australian Water Outlook; no executable version acquired|secondary model comparator only; Root-zone modelled0-1m percentage of capacity, not a measured90cm profile|Exact selected product terms NOT_ESTABLISHED; do not infer data rights from model-code licence|Product file/version/licence/assimilation audit and depth mismatch|
|[SMAP_L3](https://nsidc.org/data/spl3smp/versions/9) — SPL3SMP v9; DOI10.5067/4XXOGX0OOW1S|surface context only; Daily36km, surface moisture; not root-zone profile; since2015-03-31|NASA citation requirement; free Earthdata login needed for listed data access; no login used|Credential boundary; footprint/depth mismatch; actual flags/missingness uninspected|
|[SMAP_L4](https://nsidc.org/data/spl4smgp/versions/8) — SPL4SMGP v8; DOI10.5067/T5RUATAQREF8; PSD1.7 2025-06-23|secondary model comparator only; 3hourly9km; surface0-5cm and rootzone0-100cm|NASA citation required; access route not used|Depth/area mismatch; exact version/files/rights-access and lineage|
|[ERA5_LAND](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land?tab=overview) — CDS reanalysis-era5-land DOI10.24381/cds.e2161bac|secondary model/context; not target; Hourly0.1deg; layers0-7,7-28,28-100,100-289cm;1950-present|Catalogue CC-BY licence verified; no credentials used|Exact retrieval vintage, temporal availability and depth adaptation|
|[FOUR_SITE_ERA5](https://github.com/simon947161/eco-agent-system/blob/c1e762091e46227af7a1857abaa22239dbde5e7c/docs/tasks/climateos_desf_001/DATA_READINESS.md) — PR20386fc57d; PR206c710f0a; P0 auditc1e7620|architecture/context reference; Four representative points;0-100cm ERA5 stock;84displayed UTC days, not farms or sensors|Reuse original source register and fixed public artifacts; no republishing raw data|No independent target; UTC versus09:00 support mismatch|
|[DEA_FC](https://knowledge.dea.ga.gov.au/data/product/dea-fractional-cover-landsat/) — ga_ls_fc_3; Landsat5/7 v2.5.0;8/9 v2.5.1; dataset145498|land-cover/change covariate only; 30m green/non-green/bare fractions;1986-present|CC BY4.0 verified|Pixel/site representativeness and QA; optional P2-B exclusion by default|
|[SOILGRIDS](https://isric.org/explore/soilgrids) — SoilGrids250m2.0; exact layer asset not selected|static soil priors only; 250m;0-5,5-15,15-30,30-60,60-100,100-200cm|CC BY4.0 verified for current maps|Exact version/layer/quantiles; point support and local hydraulic calibration|
|[SLGA](https://esoil.io/TERNLandscapes/Public/Pages/SLGA/ProductDetails.html) — Product-specific CSIRO DAP version not fixed|static soil priors only; Soil properties incl DUL/LL/AWC, layer-specific support|Product page CC BY; exact asset licence/version still required|Asset/version/rights/uncertainty and access; no soil raster acquired|
|[GEOFABRIC](https://www.bom.gov.au/water/geofabric/download.shtml) — Reuse PR206v3.3; current download page confirms3x services, not exact latest minor version|topology candidate only; Directed river network, node/reach identifiers; not hillslope flux|CC BY4.0 verified|Site snapping IDs, independent terrain check, direction and management|
|[COP_DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) — Reuse prior GLO30; exact tile edition not selected for P2-B|topographic context; 30m DSM includes vegetation/buildings; not surveyed bare-earth slope|GLO30 public licence with attribution; exact selected tile/notice required|Exact tile/version/datum and independent flow-direction validation|

## 实际站号和支持

坐标来自公开元数据，非现场复测。OzNet为2008文档WGS84；FF/CosmOz未核实具体datum。距离仅为Haversine筛查距离，不能证明同流域或土地利用相同。

|提供方:站号 / 名称|纬度,经度|深度支持cm|历史/QC/许可结论|
|---|---|---|---|
|OZNET:A1 / Keenan|-35.497, 148.106|[[0, 30], [30, 60], [60, 90]]|CANDIDATE_NOT_ADMITTED; history/QC详情见stations.json; rights=UNKNOWN|
|OZNET:A2 / Strathvale|-35.428, 148.132|[[0, 30], [30, 60], [60, 90]]|CANDIDATE_NOT_ADMITTED; history/QC详情见stations.json; rights=UNKNOWN|
|OZNET:A3 / Weeroona|-35.4, 148.101|[[0, 30], [30, 60], [60, 90]]|CANDIDATE_NOT_ADMITTED; history/QC详情见stations.json; rights=UNKNOWN|
|OZNET:A4 / Rochedale|-35.373, 148.066|[[0, 30], [30, 60], [60, 90]]|CANDIDATE_NOT_ADMITTED; history/QC详情见stations.json; rights=UNKNOWN|
|OZNET:A5 / Crawford|-35.36, 148.085|[[0, 30], [30, 60], [60, 90]]|CANDIDATE_NOT_ADMITTED; history/QC详情见stations.json; rights=UNKNOWN|
|OZNET:K8 / Benwerrin|-35.31627, 147.34387|[[0, 30], [30, 60], [60, 90]]|CANDIDATE_NOT_ADMITTED; history/QC详情见stations.json; rights=UNKNOWN|
|OZNET:K11 / Silver Springs|-35.27202, 147.42902|[[0, 30], [30, 60], [60, 90]]|CANDIDATE_NOT_ADMITTED; history/QC详情见stations.json; rights=UNKNOWN|
|OZNET:K12 / Samarra|-35.2275, 147.485|[[0, 30], [30, 60], [60, 90]]|CANDIDATE_NOT_ADMITTED; history/QC详情见stations.json; rights=UNKNOWN|
|OZNET:K14 / Kyeamba Mouth|-35.12493, 147.4974|[[0, 30], [30, 60], [60, 90]]|CANDIDATE_NOT_ADMITTED; history/QC详情见stations.json; rights=UNKNOWN|
|OZNET:M1 / Cooma Airfield|-36.293, 148.971|[[0, 30], [30, 60], [60, 90]]|CANDIDATE_NOT_ADMITTED; history/QC详情见stations.json; rights=UNKNOWN|
|FF:adelong / Adelong|-35.467559, 147.928|[20, 30, 40, 50, 60]|DEPTH_AND_UNITS_NOT_READY; history/QC详情见stations.json; rights=UNKNOWN|
|FF:nthwagga / Harefield|-35.02403, 147.613|[20, 30, 40, 50, 60]|DEPTH_AND_UNITS_NOT_READY; history/QC详情见stations.json; rights=UNKNOWN|
|FF:kyeamba / Kyeamba|-35.469027, 147.689|[20, 30, 40, 50, 60]|DEPTH_AND_UNITS_NOT_READY; history/QC详情见stations.json; rights=UNKNOWN|
|FF:tumblong / Mundarlo|-35.190194, 147.808|[20, 30, 40, 50, 60]|DEPTH_AND_UNITS_NOT_READY; history/QC详情见stations.json; rights=UNKNOWN|
|FF:riverina-tarcutta / Tarcutta|-35.335, 147.618|[20, 30, 40, 50, 60]|DEPTH_AND_UNITS_NOT_READY; history/QC详情见stations.json; rights=UNKNOWN|
|FF:murray-culcairn / Culcairn|-35.70193, 147.027041|[15, 25, 35, 45, 55, 65]|DEPTH_AND_UNITS_NOT_READY; history/QC详情见stations.json; rights=UNKNOWN|
|FF:murray-glenroy / Glenroy|-35.722182, 147.891946|[15, 25, 35, 45, 55, 65]|DEPTH_AND_UNITS_NOT_READY; history/QC详情见stations.json; rights=UNKNOWN|
|FF:murray-kyeamba / Kyeamba|-35.40611, 147.58373|[10, 20, 30, 40, 50, 60]|DEPTH_AND_UNITS_NOT_READY; history/QC详情见stations.json; rights=UNKNOWN|
|FF:littleBillabong / Little Billabong|-35.679142, 147.565163|[30, 50, 70]|DEPTH_AND_UNITS_NOT_READY; history/QC详情见stations.json; rights=UNKNOWN|
|FF:mountaincrrd / Mountain Creek|-35.769539, 147.174503|[30, 50, 70]|DEPTH_AND_UNITS_NOT_READY; history/QC详情见stations.json; rights=UNKNOWN|
|FF:murray-munderoo / Munderoo|-35.86, 147.81|[10, 20, 30, 40, 50, 60]|DEPTH_AND_UNITS_NOT_READY; history/QC详情见stations.json; rights=UNKNOWN|
|FF:bookham / Bookham|None, None|[10, 20, 40, 60]|DEPTH_AND_UNITS_NOT_READY; history/QC详情见stations.json; rights=UNKNOWN|
|COSMOZ:7 / Temora|-34.4046, 147.5325|Dynamic effective depth typically10-30cm; not fixed90cm|ROOTZONE_SUPPORT_MISMATCH; history/QC详情见stations.json; rights=CC_BY_4_0|
|COSMOZ:9 / Tumbarumba|-35.6564, 148.152|Dynamic effective depth typically10-30cm; not fixed90cm|ROOTZONE_SUPPORT_MISMATCH; history/QC详情见stations.json; rights=CC_BY_4_0|
|COSMOZ:11 / Yanco|-35.005, 146.2992|Dynamic effective depth typically10-30cm; not fixed90cm|ROOTZONE_SUPPORT_MISMATCH; history/QC详情见stations.json; rights=CC_BY_4_0|
|COSMOZ:12 / NamadgiPark|-35.5985, 148.8177|Dynamic effective depth typically10-30cm; not fixed90cm|ROOTZONE_SUPPORT_MISMATCH; history/QC详情见stations.json; rights=CC_BY_4_0|

## 不能合并的同名对象

FF `kyeamba` 与 `murray-kyeamba` 的坐标和显示深度不同；二者也不是任意一个OzNet K站的别名。FF `adelong` 与OzNet A1–A5分别登记。FF `nthwagga` 的展示名为Harefield；`tumblong`展示名为Mundarlo。不能用名称或UI ID推断地理位置。CosmOz Yanco(11)、OzNet Y3和Y10也不是同一支持。

FF Riverina/Murray地图小样本已解析坐标与当前显示深度；Bookham仅核实ID及10/20/40/60cm显示，South East地图超时，坐标保留NULL。详情页面未证明选中了请求站点，不作为站点校准证据。当前展示没有提供固定0–90cm体积含水量。

OzNet文档的部分其他站存在底层重叠/非标准支持（如M4、K3、K5），本候选未纳入这些站。旧方法说明不能替代当前校准日志。完整站点日期、缺测比例、管理历史和允许的再分发范围未核实；索引读取触及本次大小上限即停止。

CosmOz API列出34条历史/现役记录，不等于34个现役站；Tumbarumba(9)、Yanco(11)、NamadgiPark(12)分别标记已停用。安装/停用日期不等于连续有效覆盖。CC BY4.0可确认权利，但其动态浅层足迹仍不符合90cm目标。

下一决策：优先确认OzNet候选的明确权利、逐层文件和校准/管理记录，再决定是否值得独立P2-B申请。FF若仅有相对百分数，应保持另一个未来端点提案；不能在当前协议中临时替换。允许的替代是缩小到证据足够的历史站点、继续数据准入设计，或保持DATA_NOT_READY；新增实地监测、账户、外联或费用均未在本次发生。
