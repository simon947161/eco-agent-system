# DESF-001 P2-A 补充：数据证据与 A/B/C/D 备选路径

2026-12-08 AEDT · **EVIDENCE_SCREENING_COMPLETE / DATA_NOT_READY / SCIENCE_PENDING / P2B_HOLD**

已按 [RELEASE](https://github.com/simon947161/eco-agent-system/issues/210#issuecomment-7508257764) 完成有界补证；研究前 [真实 ACK](https://github.com/simon947161/eco-agent-system/issues/210#issuecomment-7508447921) 于 06:37:51 UTC 发布。独立分支 `research/climateos-desf-001-p2a-options-210`，base `9eb7577e145e76161f9f1cd8509348b19c2904cc`。本包没有改变原端点或授权任何下一阶段。

- [中文决策简报](FOUNDER_BRIEF_ZH.md) 与 [排序矩阵](DECISION_MATRIX.md)
- [证据调查报告](EVIDENCE_REPORT.md)、[机器可读来源](sources.json)
- [另行审批的最小实验设计](NEXT_EXPERIMENT.md)、[独立性与数据谱系](LINEAGE.md)
- [实际结果](evidence/inspection_results.json)、[HTTP 日志](evidence/http_inspection.json)、[验证](VALIDATION.md)
- [资源与执行回执](EXECUTION_RECEIPT.md)、[Conversation Radar](CONVERSATION_RADAR.md)、[范围门禁](scope_gate.json)

本轮完成 8 个时间戳、2 个传感器的 Gingin 小样本准入检查；没有拟合模型、验证预测技能、执行 P2-B、外联、开户、付费、合并或部署。原始大文件未下载；仅有明确 CC BY 4.0 的小样本随包提供。网页全文与报告 PDF 不进入 GitHub。

## 冻结复用

| 成果 | 固定引用及本轮继承 |
|---|---|
| P0 PR211 | [c1e7620](https://github.com/simon947161/eco-agent-system/tree/c1e762091e46227af7a1857abaa22239dbde5e7c/docs/tasks/climateos_desf_001)：状态/通量契约、来源准入、独立目标门禁 |
| P1 PR212 | [10e08fa](https://github.com/simon947161/eco-agent-system/tree/10e08fa842e00b73baaeafb5090da5ddae505caf/docs/tasks/climateos_desf_001/p1)：合成检查通过；对精确点位水量平衡，等值线无增量收益。保留该零增量结果，不提升为真实生态证据 |
| P2-A PR213 | [4bccaad](https://github.com/simon947161/eco-agent-system/tree/4bccaad29cf1622d6a490de42499a95bd1a72f16/docs/tasks/climateos_desf_001/p2a)、[审查6235333170](https://github.com/simon947161/eco-agent-system/pull/213#pullrequestreview-6235333170)：原0–90cm端点及10/3/3年、372日purge、30事件/10恢复/3空间组不变 |
| 四地 PR203 / PR206 | [86fc57d](https://github.com/simon947161/eco-agent-system/tree/86fc57dba0d6da357888932c2f7f2bbaa7ef6bb3/docs/research/four-site-drought)、[c710f0a](https://github.com/simon947161/eco-agent-system/tree/c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8/docs/research/four-site-drought/p1)：ERA5不是独立观测；保留SILO日界、地形/管理不确定性；Dinner Plain/Batlow/Tumut/Wagga Wagga面板不变 |
| PR155 | [a2863db](https://github.com/simon947161/eco-agent-system/tree/a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30/cczps_lite/integration)：复用Field / State / ModelPort / typed graph / evidence；垂直支持仍是元数据，转换仍有identity-only限制；无新平台 |
| PR187 | `10f739581eb03d0cac71b6a1e35c182a8be4e7a1` 保持冻结 |

`python validate_package.py` 仅离线检查包及小样本事实，不联网、不运行模型。固定交付 HEAD 记录在 PR 正文与 #210 完成回执，避免文件写入自身提交号导致循环改动。
