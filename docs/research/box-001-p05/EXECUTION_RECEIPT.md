# P0.5 执行记录（提交内记录）

授权：[Founder RELEASE](https://github.com/simon947161/eco-agent-system/issues/223#issuecomment-7564932926)。真实执行者：本会话Codex；主机：DELL-DORA；[ACK已发布并回读](https://github.com/simon947161/eco-agent-system/issues/223#issuecomment-7564977683)，ID7564977683。

|项目|实际记录|
|---|---|
|开始|2026-12-10 07:34 AEDT（2026-12-09 20:34 UTC）|
|硬截止|2026-12-10 11:34 AEDT（4小时上限）|
|基线main|9eb7577e145e76161f9f1cd8509348b19c2904cc|
|独立分支|research/box-001-p05-derisk-223，从main建立，不合并PR224|
|本地隔离目录|独立box-001-p05-derisk-223研究目录；未切换或清理用户已有检出|
|允许提交范围|仅docs/research/box-001-p05/**|
|既有成果|只读复用PR224固定3db8bfc8b7c6e389e984dc44c8dcef9a5f528745及评审6268578463；三依赖双哈希校验|
|实际研究|26条来源记录；A1/A2/B及专业参照；独立校准初筛/确认设计；60条P0成本敏感性；完整服务/替换/NRE交叉点；客户/RFQ计划；AU/CN/CA官方查询边界|
|实际计算与测试|26个新测试方法通过；成本、校准设计计数和三族人工fixture输出已落盘；科学观测0|
|运行资源|Python3.14.6标准库，单进程本地短计算，无新增依赖/服务/后台任务；准确计算耗时见test_results.json|
|新增费用|A$0采购/订阅/付费API/云/GPU；未来预算都是未授权情景，没有产生支出|
|联系/实物|供应商联系0、客户联系0、账号创建0、设备连接0、物理实验0、新环境采集0|
|原成果保护|14个固定PR远程HEAD回读一致，全部仍Draft/open/unmerged，见frozen_heads.json|
|自动化边界|只读检查4个workflow：测试有路径过滤、Pages只在main推送、两个采集任务仅manual；本次不调用workflow、不改配置、不推main|
|冻结|Staging HOLD，DESF P2-B/C1、PR187与等值线零增量保留；GPU01诊断延后；GEGG只读且未写入|

本文件在创建提交前记录。**固定远程HEAD、最终Draft PR号、远程树验证、Actions实际回读及最终完成时间以随后#223完成回执为准**，避免在提交中伪造未来结果或制造自引用SHA。完成时只创建一份独立Draft PR，不合并、不部署，不再推进HEAD。

访问限制已作为证据保留：ATMS结果未取得、CNIPA注册簿未登录、CIPO HTML失败但公开PDF成功、Seeed decoder许可未识别；这些缺口没有被隐去或绕过。没有需要Founder重复提供的任务书。
