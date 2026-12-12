# GTC-001 Founder中文Slides简报

## 1｜结论
固定#231复算完全一致；补做逐站/低尾审计。使用真实NASA POWER/MERRA-2月降水完成一项中澳探索试算，但滞后扫描家族校正p=.0667，不能确认关联。地图刷新发布闭环断开，故部署HOLD。

## 2｜数值复核
固定输入SHA `dff62ac6…c5cb8e62`；4站126日键；24个汇总行逐值复现，额外96逐站指标。尾部100个空值：有效日止于11月24/25；12月1仅是日期键/请求期末，不是有效覆盖。ET0不是实际ET。

## 3｜中澳真实数据计算
NASA POWER/MERRA-2，两个矩形代理框，1981–2025，540月/框、169格/框。Lag0 RR=.971 (95%区间.608–1.364)；Lag+2局部峰RR=1.499，但13滞后max统计量校正p=.0667。未作ENSO/IOD/SAM控制、独立产品复算或因果识别。

## 4｜地图故障
周workflow只校验/存artifact，未更新数据分支manifest或Pages；HTML嵌数据快照，main Pages目标不包括四站地图。common cutoff 12月6日，SILO有插值标识。目标URL、许可、发布权限与回滚锚点不清，未运行/部署。

## 5｜系统连接
GTC变量仅作为未来HEAT-001天气边界候选。DESF承载类型/单位/来源/时间/不确定度；WaterOS/WHH/Eco Engine/ClimateOS Box可复用这些有来源的环境字段；Relationship Explorer已有滞后/不可识别门。HEAT-002及EB-001身份未证实。未改冻结模型。

## 6｜Founder下一步
集中事项见FOUNDER_ACTIONS_ZH.md：确认地图目标和回滚/许可；CMA id21产品身份/授权；是否批准预注册的独立产品遥相关复现；提供HEAT-002/EB-001权威链接。

## 7｜交付状态
研究Draft PR待ChatGPT验收；地图无PR、无Workflow Run、无已核实可访问URL。本轮费用A$0、无合并/部署。
