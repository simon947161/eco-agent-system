# B｜模型可建议，权限由独立规则决定

仅对照[公开材料](SOURCES.md)。沿用 #235 的权限、预算、证据和供应链契约，以下是建议增加的决策边界。未验证厂商性能或本项目兼容性，未重做身份协议、密码学或测试。

|公开文档或厂商描述|推断的接入位置|缺口与依赖|
|---|---|---|
|NVIDIA Nemotron 3.5 Decision 在预定义选项间分类，提供概率|提案风险标签或转人工建议|需校准与分布漂移检查。高概率不授予权限|
|Google Confidential Agents 描述可信执行环境与合规桥接|补充运行环境证明|需核对证明范围、有效期和验证者，不能证明请求获准|
|MCP TypeScript SDK v2 通过 params._meta 传递 W3C 追踪上下文|关联请求和回执|要有兼容 SDK 与追踪配置，拒收不可信身份声明，不转发敏感 baggage|
|OpenShell 文档介绍内核隔离与声明式策略|执行器限制文件与网络边界|运行平台支持及策略覆盖待核，不能靠提示词代替隔离|
|SLSA v1.2 覆盖源码及构建溯源|将发布物摘要关联构建来源|需按信任根核对产物，不能推断运行安全或宣称已达等级|
|OpenAI Computer Use 提供屏幕与动作循环|只考虑隔离、受限的操作面|截图也可能外发。每步重验目标，敏感操作需人工，当前不接入|

## 建议的决策顺序

提案（主体、动作、目标、数据等级、出口、费用上界、时限） → 可选概率分类与建议 → 独立确定性规则 ALLOW / REVIEW / BLOCK → Evidence Passport 记录决定与原因。仅 ALLOW 可进入受限执行器，随后追加结果摘要。拒绝与待审也留记录。

1. 规则仅信任独立取得的有效授权、政策版本、剩余额度与请求绑定关系。字段缺失、授权过期或不匹配、出口不在允许清单、费用未知或超限、无法记录必要证据，一律 BLOCK。模型不能改写这些输入。
2. 通过硬规则但需人工复核，或分类提示风险时 REVIEW，保持未执行。复核后重新评估。只有明确允许且无需待审的提案可 ALLOW。模型不可用时仍执行硬规则，依赖分类的场景转 REVIEW。动作或目标变化须重新提案。
3. 沿用 Passport 记录脱敏提案摘要、策略版本、建议及来源、规则决定、原因、时间、预算、关联 ID 和实际结果。追踪信息不参与授权。

纸面例子（未执行）：授权内的零费用合成表格只读汇总可 ALLOW。已在允许范围但政策要求复核的公开图表发布为 REVIEW。未授予写入、零预算下付费或受限数据外传均 BLOCK，即使模型建议放行。删除分类器也不能使上述三种禁止动作获准。

## 复核补充 · 产品边界

- Google 官方名称为 [Gemini Decisions API](https://docs.cloud.google.com/gemini/platform/models/capabilities/decisions)。[官方示例](https://codelabs.developers.google.com/getting-started-with-gemini-decisions-api)演示二元、多选和有序评分问题的概率输出。它和 NVIDIA Decision 都可作为建议来源。Confidential Agents 讨论执行环境与合规，不能代替分类接口。云端调用前须另核数据出口、缓存、区域、权限和费用，当前只作接口参考。
- [DeepSeek Computer Use](https://api-docs.deepseek.com/zh-cn/guides/computer_use/) 的官方说明涵盖客户端执行、窗口反馈及 Harness 默认关闭的内置插件，列出 V4.1-Flash-1214 起的支持范围和按应用授权。与 OpenAI Computer Use 分属独立产品，不能互证协议兼容或安全。前台控制和截图出口须独立审查，当前 HOLD。未启用插件或访问设备。
- [NVIDIA](https://developer.nvidia.com/blog/nvidia-nemotron-3-5-decision-brings-fast-accurate-decisions-to-ai-agents/) 描述约 8B 参数。按 8×10⁹ × 每参数位数 ÷ 8，16/8/4 位理论裸权重约 16/8/4 GB（十进制），不含量化元数据、缓存、激活、框架、工作区或并发开销。未验证量化可用性、显存适配、吞吐或延迟。仅建议保留分类器设计供审阅。
