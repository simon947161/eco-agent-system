# 四象地图持续更新：静态诊断 / 部署HOLD

只读检查数据分支`data/climateos-four-site-daily` HEAD `bcb2697d2cdf5635468fa29a21a57178fbc2be3a`：仅Snowy Monaro数据文件变化，无该提交对应workflow run。分支`.github/workflows/four-site-drought.yml`每周日21:17 UTC，权限contents:read，只校验/打包并保存90日artifact；不会写回数据分支、激活manifest或发Pages。`live.json` checkedAt 2026-12-12 21:45Z、asOf 12-13、common cutoff 12-06，Open-Meteo/Copernicus ERA5；SILO文件检查约21:46Z，最新日期键12-11、common cutoff仍12-06，含`interpolated_grid`。新检查时间不等于共同有效数据。HTML地图内嵌JSON，没有证据显示运行时拉取；main Pages workflow只部署`cczps_lite/dashboard`。

根因：采集检查→验证产物→持久化/激活→页面读取/部署链断开，另有per-source最新时间/common有效截止/插值混淆。未触发workflow、未改地图、无本轮workflow URL；公共可访问地图URL及获授权发布目标未核实。**HOLD**：目标、Pages权限、来源再发布许可、测试及回滚锚点未证实。没有创建地图PR，避免将研究文档PR误作部署审批。

最小修复待条件齐备：版本化快照/manifest，逐源retrieved/valid-through/QC/缺测/插值；校验成功后原子更新，失败保留last-good并显示stale；地图读固定manifest hash；schema/日期/缺测/并发/缓存/失败回退/回滚fixture测试；单独地图PR与真实预览、run、部署和回滚回执。
