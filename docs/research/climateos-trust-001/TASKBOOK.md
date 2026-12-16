# Issue #235 authoritative taskbook snapshot

Source: https://github.com/simon947161/eco-agent-system/issues/235

Issue updated_at: 2026-12-14T20:09:33Z
Retrieved: 2026-12-16. P0 only; P1 DEFERRED per dispatch. Snapshot of API body text, not an immutable Git source blob.

## 授权与边界
Founder 2026-12-15 批准建立综合研发任务。Codex 执行，ChatGPT 独立验收。半天 timebox、A$0 新增外部费用；本地或现有 GPU01；先查已有实现及任务，避免重复。独立分支 research/climateos-trust-001-20261215，独立 Draft PR，不合并、不部署、不修改冻结科学模型、不接触 Council 内部数据、不对外联系、不发行代币、不调用付费服务。只使用公开资料及合成数据。
## P0 必交付
1. NatureHash/PQC/ZKP：实际盘点仓库密码依赖、版本、调用路径、BN254 暴露面（不存在也须给检索证据）；区分 hash、签名、密钥封装、证明系统；对照 FIPS 203/204/205。设计算法版本、密钥轮换、证据续签、可信时间戳及旧证据验证策略；不自造密码。最小离线测试：篡改、未知算法、过期/撤销密钥、历史验证；没有合适库则明确 BLOCKED，不伪造 PQC。
2. Governance Runtime：对照 OpenID MCP 互操作结果，盘点现有身份、任务授权、预算、真实 ACK、执行回执与独立验收；最小合成测试覆盖越权、过期、重放、预算超限、拒绝默认、重复回执与审计记录；区分模拟与真实 OAuth/MCP 互操作，不声称认证。禁止真实凭据入库。
3. Evidence Passport/privacy：以 NIST PF 1.1 和 IETF RATS/SCITT 候选标准核查来源、许可、方法版本、输入输出摘要、权限、保留/删除、审核、算法版本。原始敏感数据不写公链。明确完整性不等于真实性或科学正确性。
## P1 时间允许
4. Carbon Registry Adapter：HKEX Core Climate/Cercarbono/EcoRegistry、澳洲 CER、CAD Trust、UNFCCC Article 6 只读字段及权限矩阵；用合成记录测试重复序列号、重复注销、来源冲突、未知状态，区分证据、法定权属与结算。无授权不得接入真实账户或交易。
5. Confidential computing：Google Agentic Compliance Bridge 与 ClimateOS Box 对照；列 TEE/远程证明硬件前提、信任根、攻击面、成本及不可验证项；普通容器不称 TEE。Ethereum EIP 7732/7928/8037/8038 与后量子路线仅作架构借鉴，核验当前状态，不做链部署。
## 原始来源起点（逐条核验日期、状态、许可、URL）
- https://blog.ethereum.org/en/2026/12/06/bn254-security-warning
- https://csrc.nist.gov/News/2024/postquantum-cryptography-fips-approved
- https://openid.net/securing-ai-agents-mcp-interoperability-results-at-gartner/
- https://doi.org/10.6028/NIST.CSWP.40
- https://cloud.google.com/blog/products/identity-security/how-confidential-agents-can-help-you-achieve-continuous-compliance
- https://www.hkex.com.hk/news/news-release/2026/261202news?sc_lang=en
- https://cer.gov.au/markets/interoperability-unit-and-certificate-registry
- https://blog.ethereum.org/2026/12/01/glamsterdam-hoodi-reschedule
- https://pq.ethereum.org/updates/
## 验收
先在本 Issue 发真实 ACK（执行者、base SHA、范围、预算、阻断），不得代造。交付 docs/research/climateos-trust-001/ 下中文简报、源码路径/依赖清单、证据矩阵（日期/状态/来源/局限）、架构与最小测试、实际命令日志、HANDOFF_TO_CHATGPT.md；报告实际耗时、费用、测试数量与 PASS/FAIL/BLOCKED、剩余风险。提交固定 HEAD SHA、Draft PR URL、完成回执至本 Issue。P0 优先，P1 超时标记 deferred；严禁声称未运行的测试通过。若已有相关任务，引用并复用，不覆盖。最终给出 GO/HOLD/NO-GO 建议及下一最小实施门槛。
