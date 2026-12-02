# 四地 SILO 日增量

本任务只扩容既有悉尼时间 08:40 的天气与 P1 审阅。公开数据分支为 `data/climateos-four-site-daily`，目录为 `docs/research/four-site-drought/`。每次读取同一次更新后回读确认的 `live.json`（包含 ERA5 原始输入及哈希）和上次 `silo-daily.json`。每日 SILO 单独版本化。周植被和月干旱接入另批。

从本固定版本的完整 checkout，在 `docs/research/four-site-drought/p1` 内执行。依赖为 Python 3.12、numpy 2.3.5、h5py 3.16.0。SILO 使用官方澳洲公共对象，不需要凭据；数据许可为 CC BY 4.0。

```sh
python -m pip install numpy==2.3.5 h5py==3.16.0
python -m unittest -v test_silo_daily
python silo_daily.py --live /tmp/live.json --live-commit "$LIVE_COMMIT" --previous /tmp/previous-silo.json --output /tmp/next-silo.json
python verify_silo_daily.py --batch /tmp/next-silo.json --live /tmp/live.json
```

初次运行省略 `--previous`。输出原生整数、换算系数、缺值和有效域、每变量四格中心、ETag、原始文件 URL、抓取时间、请求及成功载荷字节数。每年每变量最多 15 次请求、200,000 字节；跨年有需要时读取两年的对象。先取最长观测窗已闭合且十变量都有日期标记的最新日，再从同一 ERA5 证据取得当前共同截止日以内的最近 SILO 标签，保留每格缺测。最高温标记日按次日上午 09:00（UTC+10）的保守边界。原生逐格来源码缺失。相同标签的 SILO 和 UTC 日 ERA5 统计窗可能不同；SILO 派生 VPD 与 ERA5 日最大 VPD 仅并列显示。ERA5 原始压缩包及各点原文哈希由既有解析器校验。费用计数涵盖本次成功读取的网格，排除传输协议开销。

日程每次先执行原天气、P1 及半年复查逻辑，再处理 SILO。当天已有成功回执且 ERA5 输入哈希相同即可跳过。对成功新批运行离线验证，记录所用 live.json 的 Git 版本，并仅在数据分支创建或更新 `silo-daily.json`。按原文件 blob SHA 防止覆盖；冲突时先回读，两者任一已推进即基于较新输入判断是否重试。完成后回读并比较整个文档。真实零值保留为零。读取失败或日期倒退时，有旧批次的输出为 `retained`，其数据和取数时间沿用旧值，另存本次检查时间和错误；确认数据与上批一致才可写回该状态，并在后续运行重试。首次失败无可用批次则报告来源不可用。固定 #203 / #206 和 DELL-DORA 计划任务不作写入。
