# APC v0.1 | 自适应可能性计算

[任务 #256](https://github.com/simon947161/eco-agent-system/issues/256) · [中文简报](BRIEF_ZH.md) · [独立验收入口](HANDOFF_TO_CHATGPT.md) · [预注册](HYPOTHESIS_AND_FALSIFICATION_PLAN.md)

本地合成研究。仅需 Git 和 Python 标准库，在 Windows Python 3.14.4 上验证。请在现有仓库的 APC 工作树根目录执行。依赖对象已存在可跳过 fetch。程序按固定对象读取，PR 后续移动不会自动替换依赖。

~~~powershell
git fetch origin refs/pull/152/head refs/pull/212/head refs/pull/254/head
Set-Location research/cczps-apc-001
python -B apc.py serve --port 8766
~~~

打开 [本机工作台](http://127.0.0.1:8766/)，只监听回环地址。前台启动时用 Ctrl+C 停止。已占用时可改用 8767 并相应修改网址。无需联网运行或安装第三方依赖。

1. 选择隐藏机制。它只参与信号生成与事后记分，候选模型看不到此选项。初始扰动改变时，随机流也按配置重新生成。
2. 保留默认参数，将种子改为 7 并计算。APC 先追加观测。分别按“假设低信号”和“假设高信号”，第二步从等待变为可逆干预。种子 8 展示模拟复核。两者都是专供演示的开发样例。
3. 点击策略表任意一行，展开模型证据，检查每种初值的信号似然、阶段评分及终局。阈值仅用于终局。选择“模拟观测”恢复随机信号。
4. 导出 CSV 获取十种方法的行动及结果。JSON 另含假设、得分与背景。手动信号以 override 标注，不写入基准。

## CLI

在同一目录另开终端。输出目录必须尚不存在，防止覆盖证据。自定义研究请复制配置并用 --config 指定新文件。

~~~powershell
python -B -m unittest -v
python -B apc.py case --config dev.json --out local-case
python -B apc.py run --config benchmark.json --out local-batch
python -B verify.py
python -B verify.py local-batch
python -B inspect_case.py 14
~~~

verify.py 专用于锁定网格，请勿使用 -O。完整原始 CSV 使用 gzip 无损压缩。需要普通文本时可执行以下命令。

~~~powershell
python -c "import gzip,pathlib; pathlib.Path('local-actions.csv').write_bytes(gzip.decompress(pathlib.Path('results/actions.csv.gz').read_bytes()))"
~~~

## 证据索引

- [研究任务](RESEARCH_TASKBOOK.md)、[接口与复用](ARCHITECTURE_AND_REUSE_MAP.md)、[基准报告](BENCHMARK_REPORT.md)、[验证](VERIFICATION.md)、[执行回执](EXECUTION_RECEIPT.md)、[CRP](CRP.md)。
- [逐场景原始表](results/actions.csv.gz)、[分层指标](results/metrics.csv)、[锁定判据输出](results/verdict.json)、[第 14 号复核实例](results/example.json)。
- 本工具不接受真实站点数据，不进行 AMOC 预测，不建议实际干预。没有远端服务或生产接入。
