# 文档与复算检查记录

主机：HOME-GPU-01；Python 标准库；A$0。

|检查|命令/核对|结果|
|---|---|---|
|P0-A固定实现复跑|`python benchmark_era5_baselines.py --input input.json.gz`|通过；COMPLETED_BASELINES_ONLY；24汇总行；SHA与固定归档一致；约0.0118 s|
|P0-A证据比较|审计结果比较当前复跑CSV/JSON与冻结结果|通过；CSV与JSON指标完全一致；per-site展开96行|
|样本完整性|独立解析每站日期与每变量null|通过；4站日期轴一致126日连续；有效期/缺测见审计报告|
|P0-A科学语义|核对字段名、单位、cutoff|已纠正ET0语义；cutoff与最后有效日期差异已注明；土壤水补低尾p10|
|中澳计算离线复算|`python gtc_teleconnection.py --offline`|通过；读取留存原始gzip；1981-01至2025-12；540月/区；0缺月；再次运行约1.97 s|
|滞后/统计复核|结果JSON的-6..+6窗口、块bootstrap、全年循环shift max-|log RR||运行完成；家族校正p=.0667；属探索性，不宣称确认|
|PR文档一致性|链接/状态/变量、区域、费用、限制、门槛|发布前静态检查；Draft待审|

本记录不包含GIS精确多边形验证、独立产品复现、CMA登录/下载、地图部署或网页端到端测试。
