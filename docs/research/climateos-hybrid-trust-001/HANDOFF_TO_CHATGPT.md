# 独立复核交接

请从 PR 执行回执取得完整 40 位 HEAD，核对父提交 9eb7577e145e76161f9f1cd8509348b19c2904cc，只审该提交。以下为复核者建议命令，未在本次 V8 环境执行。使用独立只读快照，先审脚本，禁用网络，按 Git 原始 LF 字节核对。

```sh
git rev-parse HEAD HEAD^
git diff --name-only HEAD^ HEAD
cd docs/research/climateos-hybrid-trust-001/
sha256sum -c SHA256SUMS
node contrast.mjs | cmp - result.json
```

1. A 独立手算两组 H 与热储量，核实唯一开关、三项残差及误差不可用。文件逐字节一致也不能证明预测技巧。
2. B 忽略模型建议，逐项检查无权限、预算不足、受限出口是否均被硬规则拒绝，REVIEW 不执行。任何模型能自行放行则 NO-GO。
3. C 核对原始脚本、结果、来源、摘要、Draft 状态、实际回执与提交范围。未交 PR 附件，附件实测不适用。不得把预览公告当账号证据。另存复核摘要、时间和独立结论。
4. GO 仅指研究复核通过。证据不足 HOLD，越权、证据错配或科学夸大 NO-GO。请注明复核者、完整 SHA 和理由。本次尚未独立验收。

Founder 后续决定：是否批准合法独立观测的配对研究、指定兼容性评分量表与版本、是否另行授权隔离环境验证执行策略及附件可用性。当前均未启动。
