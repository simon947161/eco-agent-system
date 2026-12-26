# CLIMATEOS-SOLAR-GEOMETRY-001 · 独立验收交接

建议 P0 PASS，仅限研究，最终判定归 ChatGPT。实际执行为已分配 Codex 工作区 f52afc116586，Linux x86_64，CPython 3.12.14，tzdata 2026c，CPU。GPU-01 是任务标识，无法核验物理机映射。没有另开云算力、GPU、付费 API 或新增支出，A$0。

- [ACK](https://github.com/simon947161/eco-agent-system/issues/278#issuecomment-8090271931) 在架构审查后、实现前提交。首次 GitHub 工具中断，经回读无评论后用 CLI 提交。2026-12-26 08:57 UTC 起计，10:04 UTC 编写交接时约 67 分钟，含中断。最终耗时见 Issue 简报。
- base main 5b595995bd49403b403b420ef7e26fa664353e89
- [Draft PR #279](https://github.com/simon947161/eco-agent-system/pull/279)，分支 research/climateos-solar-geometry-001
- 固定最终 HEAD SHA 见 [#278 完成简报](https://github.com/simon947161/eco-agent-system/issues/278) 与 PR 正文。Git 提交内容无法内嵌自身哈希。请复制简报中的完整 SHA 至下方 PIN，并核对远端，拒绝漂移。

```sh
set -e
PIN='替换为简报中的40位SHA'
test "$(gh pr view 279 --json headRefOid --jq .headRefOid)" = "$PIN"
git fetch origin research/climateos-solar-geometry-001
git diff --name-only 5b595995bd49403b403b420ef7e26fa664353e89 "$PIN"
tmp=$(mktemp -d)
git archive "$PIN" research/climateos-solar-geometry-001 | tar -x -C "$tmp"
cd "$tmp/research/climateos-solar-geometry-001"
sh reproduce.sh
```

## 证据与验收边界

1. README.md 给出公式、假设、视频残差、六地季节对照和独立参考重建命令。solar.py 为唯一计算内核。ECOENGINE_AND_GLOBAL_EARTH_CONTRACT.md 记录审查、坐标和单位。schema.json 与 example.json 为双帧数据演示。
2. test_solar.py 和 tests.log 记录 6 项测试通过，CLI 样例及 jsonschema 4.26.0 校验通过。verify.py 以 PyEphem 4.2 生成 comparison.csv，26 组 × 4 项，0 项失败。无需安装参考包即可回放。seasons.csv 保留 300/60 秒积分比较。未运行无关生产套件。
3. 仅验证普通纬度样本的独立误差。高纬极短擦边事件、真实折射、山地遮挡、非连续民用日及跨平台末位差异仍有限制。未提供地表实测或气候预测。无生产改动、合并、部署或下一阶段授权。停在独立验收。
