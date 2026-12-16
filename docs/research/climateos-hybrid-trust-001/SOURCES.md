# 来源与许可矩阵

查阅日 2026-12-16。外部页面可变，以下均为文档层面的概述，未复制数据、代码或权重。许可列指本次使用边界，未核实的再分发权不得推定。

|一手资料|作用|许可处理|
|---|---|---|
|[ECMWF](https://www.ecmwf.int/en/about/media-centre/science-blog/2026/nudging-weather-forecasting)|A 机制说明，无数据下载|仅链接与概述，复用原件须另核条款|
|[NVIDIA Decision](https://developer.nvidia.com/blog/nvidia-nemotron-3-5-decision-brings-fast-accurate-decisions-to-ai-agents/)|B 厂商分类能力|仅链接与概述，复用原件须另核条款|
|[Google Cloud](https://cloud.google.com/blog/products/identity-security/how-confidential-agents-can-help-you-achieve-continuous-compliance)|B 合规架构|仅链接与概述，复用原件须另核条款|
|[MCP TS v2](https://ts.sdk.modelcontextprotocol.io/v2/advanced/opentelemetry)|B 追踪字段|仅链接与概述，复用原件须另核条款|
|[OpenShell](https://docs.nvidia.com/openshell/latest/index.html)|B 隔离设计|仅链接与概述，复用原件须另核条款|
|[SLSA 1.2](https://slsa.dev/spec/v1.2/)|B 溯源规范|仅链接与概述，复用原件须另核条款|
|[Computer Use](https://developers.openai.com/api/docs/guides/tools-computer-use/)|B 屏幕动作|仅链接与概述，复用原件须另核条款|
|[GitHub 公告](https://blog.github.com/changelog/2026-12-15-pull-request-artifacts-public-preview/)|C 预览范围|仅链接与概述，复用原件须另核条款|
|[GitHub REST](https://docs.github.com/en/rest/pulls/artifacts)|C 版本与权限|仅链接与概述，复用原件须另核条款|
|本目录 contrast.mjs、result.json|原创假设与合成计算|无第三方输入，沿用仓库适用条款，不另授外部材料许可|

## 既有工作复用

按公开 PR 描述和所查文件记录研究边界，未重跑或复制底层材料。下表各项仅作来源引用，底层数据使用权另核。Issue 为可变背景，固定版本对应 PR 快照。

|PR|查阅 HEAD|采用的限制|
|---|---|---|
|[#169](https://github.com/simon947161/eco-agent-system/pull/169)|[b143485ed0db7af48ecd19aa7b93c5f234cede46](https://github.com/simon947161/eco-agent-system/tree/b143485ed0db7af48ecd19aa7b93c5f234cede46)|WHH 拓扑与许可未过门，不给健康数值|
|[#217](https://github.com/simon947161/eco-agent-system/pull/217)|[a4c360f9b5a2699f7739b8dacc44983df9e07f5b](https://github.com/simon947161/eco-agent-system/tree/a4c360f9b5a2699f7739b8dacc44983df9e07f5b)|DESF 时空配对具探索性，超过 84 天不能强行识别|
|[#221](https://github.com/simon947161/eco-agent-system/pull/221)|[c4f717b15327b2145b4f6b0c1581d7c49e000a2a](https://github.com/simon947161/eco-agent-system/tree/c4f717b15327b2145b4f6b0c1581d7c49e000a2a)|对应 #219，软件回放不能证明物理恢复|
|[#231](https://github.com/simon947161/eco-agent-system/pull/231)|[ce26645cc10e163de149575b2a1d789091d2ef32](https://github.com/simon947161/eco-agent-system/tree/ce26645cc10e163de149575b2a1d789091d2ef32)|对应 #230，ERA5 派生比较不作独立真值|
|[#233](https://github.com/simon947161/eco-agent-system/pull/233)|[54849da9952d12d58d69a92208cecb1e2bff8205](https://github.com/simon947161/eco-agent-system/tree/54849da9952d12d58d69a92208cecb1e2bff8205)|对应 #232，使用修正后多滞后检验 MERRA2 p=0.3556、GPCP p=0.8605，撤回旧值 0.0667，不外推因果|
|[#234](https://github.com/simon947161/eco-agent-system/pull/234)|[b1ff6cf1733f672f85128194f917f5484e2aa8bc](https://github.com/simon947161/eco-agent-system/tree/b1ff6cf1733f672f85128194f917f5484e2aa8bc)|EVIDENCE_MATRIX.csv 中 EB-001 身份未证，不猜测模型|
|[#236](https://github.com/simon947161/eco-agent-system/pull/236)|[3e0f4022aa6961c773346f8c32d2b4b19bdbdf54](https://github.com/simon947161/eco-agent-system/tree/3e0f4022aa6961c773346f8c32d2b4b19bdbdf54)|对应 #188，既有两时段合成冷却比较不作为 S1 观测|

[任务 #238](https://github.com/simon947161/eco-agent-system/issues/238) 与 [#235](https://github.com/simon947161/eco-agent-system/issues/235) 仅作为范围与治理依赖引用。11 项兼容性评分缺项：在 #230、#232、#231 的 MASTER_RESEARCH_PLAN.md、SOURCE_REGISTRY.csv 及 #234 的 EVIDENCE_MATRIX.csv 所查范围未定位到权威十一项定义、权重和门槛。登记字段数量不能替代评分。十一项均未评分，待提供固定量表后再映射，不以零分填充。
