# CLIMATEOS-TRUST-001 · P0 防御研究索引

2026-12-16（Australia/Sydney）。任务：[Issue #235](https://github.com/simon947161/eco-agent-system/issues/235)；[真实 ACK](https://github.com/simon947161/eco-agent-system/issues/235#issuecomment-7762611776)。P1 **DEFERRED**。科学准入 **PENDING**。

本包只做公开仓库及标准核对、离线合成完整性/授权断言。没有真实目标测试、漏洞复现、连接器、凭据配置、科学计算或生产执行器。对真实环境安全、真实身份或科学结论均不作认证。

|阅读入口|用途|
|---|---|
|[FOUNDER_REPORT_ZH.md](FOUNDER_REPORT_ZH.md)|中文结论、成本、边界与建议|
|[TASKBOOK.md](TASKBOOK.md)|公开 Issue 原文快照；其中 P1 本轮不启动|
|[REUSE_AND_DEPENDENCIES.md](REUSE_AND_DEPENDENCIES.md)|#208/#209、#238/#239 复用与增量、调用路径|
|[SOURCES.md](SOURCES.md)|日期、版本、状态、许可/使用限制和核验深度|
|[CRYPTO_LIFECYCLE.md](CRYPTO_LIFECYCLE.md)|算法区别、轮换、历史验证与证据续签|
|[GOVERNANCE_AND_PRIVACY.md](GOVERNANCE_AND_PRIVACY.md)|身份与权限分离、字段/标准映射、保存与删除|
|[inventory.json](inventory.json)|三棵固定公开 Git 树的完整限定检索证据|
|[test_results.json](test_results.json)、[command_record.json](command_record.json)|实际运行输出及命令/时间|
|[EXECUTION_RECEIPT.md](EXECUTION_RECEIPT.md)|交付状态、费用和阻塞|
|[HANDOFF_TO_CHATGPT.md](HANDOFF_TO_CHATGPT.md)|独立复核入口与必须回答的问题|
|[RADAR.md](RADAR.md)|知识、想法、决定、风险、问题和下一步|

## 复跑

Python 3.10+（本次 3.14.6）、Node 支持 ML-DSA-65（本次 24.18.0）。不需要 npm/pip 安装。先确认本地具有三个公共提交对象：

```text
main baseline: 9eb7577e145e76161f9f1cd8509348b19c2904cc
PR209: 76d87f8c4a89881e3d3bf7101ff0f1d2d7f0c4e9
PR239: a8309749d3c70235239cf02f7c6c02008e4fa56c
```

在仓库根目录执行：

```text
python docs/research/climateos-trust-001/verify_package.py
python docs/research/climateos-trust-001/run_checks.py
```

先验证归档再复跑，因为复跑会更新命令时间记录。`prepare.py` 只从已有公共 Git 对象恢复 PR209 模块到被忽略的 `.cache`，核对硬编码 SHA-256 并保留 MIT 许可；不下载。若克隆缺少公共对象，可由复核者按其环境批准的方式获取上述公开版本，再运行；没有对象就失败，不悄悄改用其他 HEAD。ML-DSA 不可用则报告 BLOCKED，不改成另一算法假称通过。

43 个命名断言组：20 个密码/生命周期、18 个授权/回执、4 个 Passport、1 个物理真实性反例。组内参数循环不拆成更多“测试数”。没有把 PR209 原来的测试再次算作本轮成果。

本包归档 SHA-256 只证明文件字节一致，不签署真实身份。`MANIFEST.sha256.json` 不包含自身；独立复核需固定远程完整 Git HEAD、确认文件集合后再核验，避免“文件和清单一起被替换”的伪保证。
