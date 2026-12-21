# 授权与证据字段：增量设计

依据 PR239 B/C、原 Bondo/Scientist Runtime 源码，以及 [S06–S09](SOURCES.md)。本文件是字段及角色对照，不是 OAuth/MCP/RATS/SCITT 合规声明。

## 现有路径与新断言

|环节|现有证据|本轮实际做了什么|仍 UNKNOWN / 不执行|
|---|---|---|---|
|执行者身份|GitHub 真实 ACK；既有 runtime 的 reviewer_label|ACK 绑定合成 grant digest|fixture 标识不是 OAuth 身份；不登记账号、不调用 IdP|
|任务审批|runtime 的精确批准状态；PR239 独立规则设计|单独复制、固定 grant；proposal 无权限签发能力；缺失/过期/错资源/错主体等拒绝|无实际组织授权根、委托链、撤销发布和认证|
|预算|`budget_guard.py` 的预执行分级提示|非负安全整数 cents；未知拒绝；0 预算拒绝正成本；累积上限|不是实际计费/扣款；两分钱只是 toy 数字，没有花费|
|真实 ACK|[Issue235 ACK](https://github.com/simon947161/eco-agent-system/issues/235#issuecomment-7762611776)|本包另测相同 ACK 的幂等与错 grant 拒绝|合成 ACK 不替代这条真实 GitHub 接单回执|
|执行回执|既有 runtime 的 run receipt/quarantine|只有已允许的合成 proposal 可登记 `SIMULATED_NO_EXECUTION`；拒绝 SUCCESS 假陈述与重复冲突|没有执行器，ALLOW 是策略结果；不声称真实动作完成|
|审计/独立复核|Bondo hash 链；PR209 signed log；PR239 精确 HEAD 要求|每个合成允许/拒绝通过原 signed log；审计不可用时 BLOCK|测试公开密钥不提供真实责任追究；ChatGPT 独立验收尚未发生|

OpenID 活动中的 CIMD 对应客户端识别；OAuth flow 对应资源端 scope 与授权服务器/token 接受；EMA/ID-JAG 对应企业身份与外部服务授权。这里的五个字符串维度只是局部契约，**没有实现这些协议**，也没有获取或检验真实 token。预算、科学门槛、证据许可仍需额外任务政策，不能从“身份已认证”推导出批准。

`FixtureGovernance` 是测试夹具，不是新中枢。没有并发锁、数据库事务、崩溃恢复、持久去重、完整 JSON 解析硬化或远程策略发布。PR209 验证器保留 100 条日志上限；本轮不做容量/DoS 测试。内存状态与写日志不是生产级原子事务，因此不能接实际执行器或计费。不会自动将此夹具移植进现有 runtime。

## Evidence Passport 增量字段

原 Bondo v0.1 的严格字段不能被直接塞入新字段；建议通过有版本的**关联 overlay**，指向原 passport ID/版本及摘要，由维护者另批迁移。本轮只给出 fixture 校验，不修改原 schema。

|字段/保存内容|复用对象或标准关系|未知/不满足时|
|---|---|---|
|来源 URL、发行者声明、取得时间、来源版本、Git HEAD/blob/path|原 evidence/claims；来源与声明分开|标记 MISSING_EVIDENCE，不补造时间或身份|
|许可链接、许可版本、允许用途/再分发、审查者|原 permitted/prohibited uses；PF 治理/沟通层|公开可读不能自动转开放许可；UNKNOWN → HOLD|
|方法/模型版本、输入/输出原字节摘要、单位与时空边界|原 Evidence/科学报告，PR209 canonical 限制|字段存在不代表模型正确；物理与科学准入独立|
|主体、资源、目的、数据分类、目的地、批准/到期、预算|PR239 的独立规则；PF 控制/保护层|未知、超出授权或过期 → BLOCK；不得由 LLM 补许可|
|签名/哈希算法、参数/序列化、key_id、政策版本|版本化 envelope；SCITT 的声明/回执区分|不支持版本 → REJECT；不得回退|
|证据本体、评估政策、评估结果、依赖方决策|RATS 的角色/数据流概念映射|角色对照不宣称远程证明或可信硬件|
|保留期限/依据、保管者、删除范围、删除记录与合法保留例外|PF 风险识别/治理/控制/沟通/保护的拟议映射|不得承诺公链删除；期限未知 → HOLD；现实法律判断需专审|
|独立复核者、精确 reviewed HEAD、范围、结论、复核时间|原 human review + PR239 C|执行者自测不等于独立复核；PENDING 不能自动提升|

本包 `assessPassport` 仅检查 **11 个合成字段**（来源、许可、方法版本、输入/输出摘要、权限、保留、删除、review、算法、science）及边界。它不解析现实许可证/保留法，不完成上表全部富结构字段，也不验证日期的法律效力。高层 PF 映射不是 PF 全部子类别的正式控制评估。

## 保存、删除与权限

保留公开仓版本、我们写的来源摘要、运行输出、文件清单和真实 GitHub 回执。第三方网页只保存引用/短释义，原网页字节没有封存。敏感资料不进 Git、公链或本包；即便只放 hash，低熵输入仍可能被猜测关联，不能把 hash 当匿名化。

未来私有证据建议把内容放在有授权的唯一受控存储，公共层仅保留经过披露审查的最小引用；撤回/删除保留最小 tombstone 与原因，不披露原敏感值。保留例外、备份删除、访问日志、权限撤销和删除证明需由信息拥有者及审查者确认；本轮只提出字段，无实际私人文件、权限或备份动作。

SCITT RFC9943 §7.1 的回执验证与依赖方政策是参考；本包没有 COSE/CBOR 或 inclusion/consistency proof。RATS RFC9334 §10 freshness 需要信任政策，本包整数时间和 map 只能演示拒绝分支。所有状态独立保存：字节完整性、来源可信度、许可、授权、科学准入、资产/监管资格不能合并成一个“可信”绿灯。
