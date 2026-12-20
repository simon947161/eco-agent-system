# BOX–001 P0.5：先验证现成接入，再决定是否制造

2026-12-10 AEDT。状态：桌面去风险研究完成；没有实物实验、采购、接入或商业发布。

控制：[Issue #223 RELEASE](https://github.com/simon947161/eco-agent-system/issues/223#issuecomment-7564932926)；[真实 ACK](https://github.com/simon947161/eco-agent-system/issues/223#issuecomment-7564977683)。只读复用 [PR224 固定版本](https://github.com/simon947161/eco-agent-system/tree/3db8bfc8b7c6e389e984dc44c8dcef9a5f528745/docs/research/climateos-box-001-p0) 与 [独立评审](https://github.com/simon947161/eco-agent-system/pull/224#pullrequestreview-6268578463)，不改写 P0。

先读 [中文决策简报](FOUNDER_BRIEF_ZH.md)。其余文件按决策追溯：

|问题|证据/产物|
|---|---|
|现成方案和自主节点能否等价比较？|[路径与接入](OPTIONS_AND_INTEGRATION.md)|
|什么证据才能证明点水分测得准？|[独立校准设计](CALIBRATION_PROTOCOL.md)|
|何时值得自制，399/499 是否可行？|[完整成本情景](COST_DECISION.md)、[参数](inputs.json)、[实际计算](evidence/cost_results.json)|
|客户是否需要、愿意维护及付费？|[客户与未来 RFQ 计划](CUSTOMER_AND_RFQ.md)|
|名字和产权是否可用？|[官方查询与品牌 HOLD](BRAND_AND_RISKS.md)|
|实际做过哪些验证？|[测试证据](TEST_EVIDENCE.md)、[日志](evidence/test_output.txt)|
|依据、冻结及后续行动是什么？|[来源登记](sources.json)、[CRP](CONVERSATION_RADAR.md)、[执行记录](EXECUTION_RECEIPT.md)|

## 离线复算

Python 3 标准库，无依赖安装、网络请求、设备访问、生产写入或后台进程。运行时传入已存在的 PR224 固定检出目录；程序先核对三份文件的 SHA256 和 Git blob SHA，再只读导入其 `costs()`。不得用可变 main 或其他 PR224 版本替代。旧代码不在本包复制，完整 [固定依赖](upstream_pins.json)。审阅者可从上方固定版本链接取得这三份文件。

```powershell
python -B run_research.py --p0-dir '<PR224固定检出>/docs/research/climateos-box-001-p0'
python -B verify_package.py
```

仅运行新增测试不需要 P0 检出：`python -B -m unittest -v test_research`。证据输出写在本目录 `evidence/`；上游只读。上游路径错误或哈希不符立即失败。`fixture_adapter.py` 只是解码后假数据的纯函数映射，不是已工作的传感器驱动，不是持久化队列，不是新的发布者。

固定远程 HEAD、Draft PR 和远程回读结果写在 PR 描述与 #223 完成回执，避免在提交内自引用自身 SHA。资源用量及完成状态以该回执为准。
