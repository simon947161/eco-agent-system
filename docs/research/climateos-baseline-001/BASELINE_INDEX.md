# ClimateOS Research Baseline v0.1 — December 2026

**范围：**截至 2026-12-13，在现有仓库中回读、归档并标注已存在的 ClimateOS/Eco Engine 研究与接口。收尾/固化阶段，不新开科学方向；A$0。此索引是验收快照，不是所有模块已部署或科学结论全部已接受的声明。

## 当前验收状态

- **PR #233 GTC-001：READY FOR REVIEW**, HEAD `54849da9952d12d58d69a92208cecb1e2bff8205`, unmerged. 独立Codex离线重算完成；ChatGPT早前静态审阅仅COMMENTED，未运行Python；修正后头部尚待重新验收。合并门证据不足：当前commit没有状态检查，尚无APPROVED review，connector未提供branch protection规则视图。故不合并。
- GTC的地图数据更新链依然**BLOCKED/HOLD**：没有已验证的发布目标URL、许可/写权限和回滚部署SHA。本轮没有地图PR或部署。
- 旧P1/HEAT等草稿保持原状，不将accepted/FROZEN标签混作PR merged。

## 成果入口

- [GTC-001 PR #233](https://github.com/simon947161/eco-agent-system/pull/233)：校正后的独立研究和数据计算。
- [Issue #232](https://github.com/simon947161/eco-agent-system/issues/232)：GTC任务/执行回执；ACK [#7663356004](https://github.com/simon947161/eco-agent-system/pull/233#issuecomment-7663356004)；更正说明 #7663475474。
- GEGG-BOX-VENTURE-001：在仓库精确搜索未找到同名任务；与本基线的关系仅来自本任务书，标 `NOT_VERIFIED`。
- 本包的核心状态/证据：[科学基础](SCIENTIFIC_FOUNDATION.md)、[计算登记](COMPUTATION_MANIFEST.json)、[证据矩阵](EVIDENCE_MATRIX.csv)、[数据目录](DATA_CATALOG.csv)、[架构](SYSTEM_ARCHITECTURE.md)、[Box硬件需求](BOX_HARDWARE_REQUIREMENTS.md)、[路线图](RESEARCH_ROADMAP.md)、[存储清单](STORAGE_MANIFEST.md)、[文章证据素材](ARTICLE_EVIDENCE_ZH.md)、[执行回执](EXECUTION_RECEIPT.md)、[ChatGPT交接](HANDOFF_TO_CHATGPT.md)。

## 状态标签

`VERIFIED` = 对指定证据/计算完成可复核检查；`EXPLORATORY` = 真实或模拟数据上的探索，不能提升为因果/预测结论；`DESIGN` = 架构/合同/接口文本；`BLOCKED` = 有明确数据、许可、目标或审批门未满足；`FROZEN` = Founder指示保持不变，不代表部署。

本基线按“已做什么/没做什么”留档；未来升级需新Founder任务。

