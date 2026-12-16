# 公开来源与证据矩阵

核验日 2026-12-16。以下为官方页面/仓库的**元数据与短释义**，未归档第三方全文、数据包、账号资料或媒体。网页摘要不等于原始网页字节存档；页面内容 SHA-256 为 **NOT_CAPTURED**，本包清单只覆盖我们写出的研究文件。未来复核应保留访问日期与版本变化，不能拿本包摘要冒充官方原件。

|ID/官方来源|日期与当前状态|支持什么/核验深度|不支持什么；许可处理|
|---|---|---|---|
|S01 [Ethereum BN254 advisory](https://blog.ethereum.org/en/2026/12/06/bn254-security-warning)|2026-12-06；官方安全公告|阅读公告正文；提示 BN254 的经典安全问题，需要核对实际依赖|不证明 ClimateOS 使用该曲线；未研究或复现攻击。再分发许可未核验，仅链接/释义|
|S02 [NIST 批准公告](https://csrc.nist.gov/News/2024/postquantum-cryptography-fips-approved)|2024-08-13；正式标准发布说明|用于关联下列三个标准的不同作用|不证明特定库已获认证；未复制全文|
|S03 [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final)|2024-08-13 Final；2025-11-17 planning note 指向潜在勘误|读官方目录、摘要及状态；ML-KEM 是密钥封装|未审计勘误表细节或实现一致性；不是签名。仅引用，全文再分发条件未专项核验|
|S04 [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)|2024-08-13 Final；2026-07-31 planning note 提醒若干待更正小问题|读摘要/状态；ML-DSA 是数字签名|本包不是标准算法重实现、已知答案向量验证或认证；未下载勘误表|
|S05 [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)|2024-08-13 Final|读摘要/状态；SLH-DSA 是无状态哈希型签名|不同于给文件求 SHA-256；本轮未运行 SLH-DSA。仅链接/释义|
|S06 [OpenID MCP interoperability](https://openid.net/securing-ai-agents-mcp-interoperability-results-at-gartner/)|2026-12-08；基金会互操作活动报告，非本仓认证|读 Test details/Results：CIMD、OAuth flow、EMA/ID-JAG；32 个实现至少一类、16 个三类通过是报告自述|未独立重跑参与者测试；本包只做字段/角色对照。网站版权保留，不复制测试日志|
|S07 [NIST Privacy Framework 1.1](https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final)|2026-12-08 Final；CSWP 40；2025 草案已被替代|官方目录/摘要/版本历史，及官方 PDF 索引中的功能概览；用于自愿隐私风险管理的高层映射|不是逐条控制合规认证或法律意见；完整 PDF/条款映射尚未审计。DOI 首次访问失败，转官方目录成功，无权限绕过|
|S08 [RATS RFC 9334](https://www.rfc-editor.org/rfc/rfc9334.html)|2023-01；Informational，不是 Standards Track|阅读角色/数据流/信任关系与 freshness 段落；区分证据产生者、验证者、依赖方|不是 TEE 实现或本机远程证明。IETF Trust/BCP78 文档条款；不搬运全文或代码组件|
|S09 [SCITT RFC 9943](https://www.rfc-editor.org/info/rfc9943/)|2026-06；**Proposed Standard**|目录、摘要、signed statement/receipt 相关段落；不再把它当未发布草案|本包不是 COSE/CBOR、透明日志 inclusion/consistency 互操作实现。IETF Trust 条款，仅链接/释义|
|S10 [Node 24.18 crypto](https://nodejs.org/download/release/v24.18.0/docs/api/crypto.html)|版本固定 24.18.0；API 文档|密钥类型表、`generateKeyPairSync`、`sign/verify`；结合本机实际运行|API 支持不是安全认证或审计；不复制文档/实现。网站全文再分发许可未专项核验|
|R01 [PR209 源模块](https://github.com/simon947161/eco-agent-system/blob/76d87f8c4a89881e3d3bf7101ff0f1d2d7f0c4e9/docs/research/web3-trust-001/demo/evidence.mjs)|固定 Git SHA；研究 Draft|完整阅读代码/测试/威胁模型，运行时直接复用模块|公开 RFC 测试密钥不能认证人；本仓 MIT，缓存同时保存 LICENSE|
|R02 [PR239 B.md](https://github.com/simon947161/eco-agent-system/blob/a8309749d3c70235239cf02f7c6c02008e4fa56c/docs/research/climateos-hybrid-trust-001/B.md)、[C.md](https://github.com/simon947161/eco-agent-system/blob/a8309749d3c70235239cf02f7c6c02008e4fa56c/docs/research/climateos-hybrid-trust-001/C.md)|固定 Git SHA；研究 Draft|完整阅读两文件，复用规则分离与精确 HEAD 交接设计|不把 PR 正文描述的其他评审自动当作本轮独立验收；本仓 MIT|

**P1 来源未调查**：Carbon registry/TEE/Google/以太坊执行路线留到另行授权，不借“时间允许”扩大本轮范围。

许可判读纪律：公开可读不等于开放再分发；不把仓库 MIT 自动赋给引用网页。官方发布时间是页面自述；没有可信时间戳服务为本次读取作证。保存清单、Git HEAD、来源 URL、版本和短释义，给复核者准确指出“实际读过什么”，而非伪造取证完整性。
