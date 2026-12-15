# AI-WATER-001 P2｜执行回执与复核记录

**PARTIAL · 2026-12-15 AEDT · A$0。** 已完成供水、废液和实际运行的公开证据筛查与离线算术核对。UTS 逐页核验受阻。未获证实的现场运行、接收与处理能力继续标为 UNKNOWN，项目可行性 INCONCLUSIVE。

- 授权为 [#198 12 月 4 日](https://github.com/simon947161/eco-agent-system/issues/198#issuecomment-7395019726)及[12 月 7 日](https://github.com/simon947161/eco-agent-system/issues/198#issuecomment-7466720814)的延续。[领取 ACK](https://github.com/simon947161/eco-agent-system/issues/198#issuecomment-7719244097) 于 11:53:26 发出。之前核查 #198、#207、GEGG #7、相关 PR、分支和可见任务，未见重复 P2 执行。#207 与 #8 属上一阶段。
- 执行者为 Codex，GPT‑6.3 Astra，Windows GPU01 对应主机，推理档位未核实。当前目录非 Git 工作树。以 GitHub 连接器从 main `9eb7577e145e76161f9f1cd8509348b19c2904cc` 独立提交到 `research/ai-water-001-p2-198-20261215`。仅 `research/ai-infra-001/ai-water-001/`。固定 HEAD、远端回读和结束时间见本次 Draft PR 与 #198 回执。
- 已核对 [#207](https://github.com/simon947161/eco-agent-system/pull/207) 的分支和固定头 `809a95be6f0dbf41f24bec2886fcc2f92e8e6d54`、[GEGG #8](https://github.com/simon947161/gegg-company-foundation/pull/8) 的分支和固定头 `c84448a9c56bfaee251734ebd935aa9226dc546e`，均为 Draft。上游未合并，使用固定引用。共享上限 4h，给 ClimateOS 预留最多 3h，GEGG 1h，实际依回执时间戳。外部付费调用、安装、模型运行、运行时改动、合并与部署均为零。资料来自公开来源和指定仓库，未使用内部市政数据或非正式案例笔记。
- [简报](FOUNDER_BRIEF_ZH.md)给出三项决定。[审查与计算](REVIEW_ZH.md)、[来源登记](sources.csv)、[证据样表](passport.csv)、[离线复算](balance.py)和[禁用任务清单](api_task.json)构成复核包。只交接已核实范围和明确缺口，接收方为 [GEGG #7](https://github.com/simon947161/gegg-company-foundation/issues/7)。

## 取证、许可和缺口

[来源登记](sources.csv) 共 35 条，含指令、待取原件及固定上游引用。20 条有本轮标准 GET 响应体长度与 SHA-256。这个数字包括网页、许可页和附件。HTML 可能随时间更新。网页阅读与独立文件指纹核对是两条记录，哈希仅对应取得的字节。拒绝访问即停止该路径，无代理重取。

- `PUBLIC_READ_AND_GET` 表示查阅公开内容并取得响应体。W1–W5 和 T4 的公开页面可读，另取字节时收到 403。T3 只采信公开摘要，单独 GET 未确认正文身份。J1 基于 #207 原件矩阵及其登记哈希，直接下载 403。P1 的 DOI、出版者文件在网页工具不可用，标准 PDF GET 返回 403。沿用 #207 的 P09PDF 定位和存档指纹，未重新认证全文。
- 依标题、作者、文件名查公开原件及可用的授权附件，未取得 UTS 16 页讲义。U0 是指令中的数字，U1 仅登记文件名和目标页次。停止所有依赖原件的断言。需取得有权查看的副本后，按原始分母、温度假设、物种和量纲逐页复核。供水、合成账和公开案例可独立审查。
- 署名 © Independent Pricing and Regulatory Tribunal (2026)。IPART 默认 CC BY 3.0 AU，适用 L1 例外和具体文件条款。[IPART](https://www.ipart.nsw.gov.au/Home) · [许可](https://creativecommons.org/licenses/by/3.0/au/)
- NSW DPHI 自有材料按 L2 默认 CC BY 4.0，排除标识与第三方内容。IPC 依 #207 L01，商业用途需另核。`Owner` 表示权利留原作者，本次未核实再发布许可。本文仅作中文归纳、索引与独立计算，未分发来源 PDF。〔L1、L2、B2〕

## 复核步骤与 GEGG 交接门槛

在本目录运行 `python balance.py`（标准库，启用断言）。输出 JSON 到标准输出，不发网络请求。检查三种浓缩倍数、质量与水量闭合、1 GW 量纲、两个脉冲、缺失值传播、18 行模板来源引用及 API 开关。按流量公式独立核对 19,400 ÷ 365 ÷ 3 = 17.716895 ML/d。每个样例均有 2 kg，平均负荷分别为 1 和 8 kg/h。

GEGG 内部假设是把供水权、回用承诺、接收条件和计量证据分开能减少误判。可从下列反例检查模板的边界。

| 输入 | 允许记录的结论 | 应保留的缺口 |
|---|---|---|
| S4 建设许可、s73 条件及收集罐 | 有建设依据与回用措施 | 供水实绩、剩余工业废液的去向 |
| Julius 的 B37 和设计 WUE | 存在计量义务与设计估计 | 实测运营水效 |
| Mamre 收费估算、干冷方案 | 基数冲突待核 | 实际排放和厂网容量 |
| 合成批次同为 2 kg | 小时负荷不同 | 实测浓度、峰值和许可 |
| UTS 文件名与转述值 | 可核对给定输入的数学关系 | 原件、化学危害与场址适用性 |

若用现有清单也能同样区分全部反例，或关键字段始终没有可取得的凭证，新增服务价值待否证。客户需求、付费意愿及现场验证均无证据。UTS 专项验证留在来源门槛。该包的算术通过只说明给定输入的内部一致性。
