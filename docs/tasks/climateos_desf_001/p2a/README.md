# DESF–001 P2-A：根区土壤水分亏缺与恢复

2026-12-08 AEDT · **P2A_DESIGN_COMPLETE / DATA_NOT_READY / SCIENCE_PENDING / P2B_HOLD**

本包完成数据准入调查和科学验证设计。没有独立根区目标通过全部准入门槛，没有运行真实环境模型、训练模型或计算验证技能。没有合并、部署、启动 P2-B 或修改既有采集器。

- [中文 Founder 简报](FOUNDER_BRIEF_ZH.md)
- [来源及站点准入矩阵](ADMISSION_MATRIX.md)，规范记录为 [sources.json](sources.json)、[stations.json](stations.json)
- [单一端点及水量边界](ENDPOINT.md)
- [预注册验证方案](VALIDATION_PROTOCOL.md)、[冻结的 P2-B 待审门槛](p2b_gate.json)
- [实际检查及执行回执](EXECUTION_RECEIPT.md)、[检查结果](evidence/package_checks.json)、[证据清单](evidence/manifest.json)
- [Conversation Radar](CRP_HANDOFF.md)

## 授权和复用

[Founder RELEASE](https://github.com/simon947161/eco-agent-system/issues/210#issuecomment-7502705272) 只批准半天、增量 A$0 的 P2-A；[真实 ACK](https://github.com/simon947161/eco-agent-system/issues/210#issuecomment-7502739948) 已在调查前提交。独立分支 `research/climateos-desf-001-p2a-210` 基于 main `9eb7577e145e76161f9f1cd8509348b19c2904cc`。

| 已有成果 | 固定引用和沿用结论 |
|---|---|
| DESF P0 PR211 | [c1e7620](https://github.com/simon947161/eco-agent-system/tree/c1e762091e46227af7a1857abaa22239dbde5e7c/docs/tasks/climateos_desf_001)：来源登记、准入门、状态/通量契约、独立目标缺口 |
| DESF P1 PR212 | [10e08fa](https://github.com/simon947161/eco-agent-system/tree/10e08fa842e00b73baaeafb5090da5ddae505caf/docs/tasks/climateos_desf_001/p1)：合成数值检查通过；相对精确点位水量平衡，等值线无增量收益；没有真实预测或生态验证 |
| 独立审查 | [review 6232962521](https://github.com/simon947161/eco-agent-system/pull/212#pullrequestreview-6232962521)：保留上述限制，独立实测和公平基线先行 |
| 四地 PR203 | [86fc57d](https://github.com/simon947161/eco-agent-system/tree/86fc57dba0d6da357888932c2f7f2bbaa7ef6bb3/docs/research/four-site-drought)：ERA5 根区估计不是独立观测 |
| 四地 PR206 | [c710f0a](https://github.com/simon947161/eco-agent-system/tree/c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8/docs/research/four-site-drought/p1)：SILO 日界、地表支持、地形及管理不确定性；四地不构成已验证连通流域 |
| 既有运行接口 | [PR155 a2863db](https://github.com/simon947161/eco-agent-system/tree/a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30/cczps_lite/integration)：复用 Field / State / ModelPort / typed graph / evidence；没有增加第二个平台 |
| 冻结工作 | PR187 保持 `10f739581eb03d0cac71b6a1e35c182a8be4e7a1`，本包不修改 |

原始观测仍由来源持有；本包只记录准入元数据、网页小样本的哈希及检查结果，不复制四地原始档案。当前接口的垂直支持仍是元数据，图转换仍有 identity-only 限制；未来根区适配器需要独立审查，本报告不是可执行适配器。

## 复查

从本目录运行 `python validate_package.py`。它检查文档、门槛、来源/站点关联、深度支持、证据哈希和 DATA_NOT_READY 的一致性；不访问网络、不读取观测序列、不拟合模型。联网检查脚本位于 `evidence/tools/`，**不由验证脚本自动运行**；其公开页面会随时间变化，重读结果不能覆盖本次证据。
