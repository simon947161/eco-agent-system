# GTC-001 Founder中文Slides简报（统计更正后）

## 1｜阶段结论
完成固定归档复算、四站地图只读故障诊断、公开数据准入，并用NASA POWER和NOAA GPCP两套月降水产品完成有界中澳探索。发现并修复了跨滞后置换测试的配对错误。两产品都未确认中澳低降水同步。这个负结果不否定归档复算、地图诊断、接口设计和其他研究成果，也不能证明物理遥相关不存在。

## 2｜固定复算
#231归档SHA为`dff62ac6fa7e088e5d5ea970479cf7a3aba92d696c29ba6c237f9c13c5cb8e62`。原24 pooled 指标逐值重现，新增96逐站审计，发现100个null；Tmax有效到11月24日、其他变量11月25日。ET字段是参考ET0而非实际ET。

## 3｜中澳计算及更正
NASA POWER/MERRA-2 1981–2025共540月，lag+2局部RR=1.499；正确的13滞后/44全年shift family检验p=.356。旧版p=.067撤回，因为置换时错把目标序列与source按lag0配对。
独立NOAA GPCP V2.3同框、共同期1981-01至2024-03共519月，lag+2 RR=1.346，正确family p=.860；等权/余弦面积和去趋势敏感性仍未确认稳健关联。滞后单项bootstrap区间没有做13项调整。

## 4｜地图与准入
更新工作流只做检查并留artifact，没有刷新manifest或Pages；HTML内嵌旧快照。真实目标、权限、再发布许可和回滚点未核实，故不部署。CMA id=21仍无法映射；CRA月与V1.5逐小时是不同资源。

## 5｜系统接续
GTC天气变量是未来HEAT-001边界候选，不改冻结模型。DESF字段、Eco Engine、WaterOS、WHH和ClimateOS Box按来源/单位/时间/不确定性连接；Relationship Explorer已有滞后和NOT_IDENTIFIABLE能力。HEAT-002/EB-001正式身份未核实。

## 6｜验收与下一步
独立复算证据和脚本见`INDEPENDENT_RECALC_EVIDENCE.md`；原始区域数据和复算见`GPCP_REPLICATION.md`；NASA Power纠错见`GTC_TELECONNECTION_REPORT.md`。地图保持HOLD；GPCP/Nav data许可和引用明示；费用A$0。残余科学问题（指数协变量、低频共同驱动、样本外预测）列为新阶段预注册事项，不以调参追显著。
