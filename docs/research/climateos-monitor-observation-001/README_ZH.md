# ClimateOS Monitor · 四地历史观察 v1

**双击同目录 index.html**，用本机 Chrome 打开。无需服务、联网、账户或安装。入口内嵌冻结数据和 SHA-256 检查，需支持 file:// 的 Web Crypto。校验错误时停止显示，请还原固定提交。内嵌检查可发现数据损坏，文件自身的可信性须另核对 Git 与回执哈希。

默认 Tumut 2019-12。左右按钮、滑块或方向键按月移动，切换时期可进入基准期。点地点卡切换曲线，展开双源表下的记录查看字段与来源。验证期事件按钮会定位到地点与月份。SILO 模式只呈现雨量，切回 ERA5 恢复联合诊断。差异列表始终以验证期为范围。文字卡片、双源表和记录提供曲线的逐月文本等价信息。

## 离线复核

在本目录运行，Python 标准库和 Git 需要本地已有 #259 的固定对象。独立导出时将 $repo 指向拥有该对象的本地仓库。浏览器回放用已有 Node 24 和 Chrome，另可用环境变量 EDGE 指向兼容 Chromium 程序。脚本只通过临时浏览器的本机调试端口操作页面，重写当前目录截图，建议在导出副本运行。

```powershell
$repo = (Resolve-Path ../../..).Path
git -C $repo cat-file -t 28f7bd44a88c36af3982595796ed4563728e17aa
python -B adapter.py $repo
python -B test_adapter.py $repo
node browser.mjs
Get-FileHash index.html
```

逐字节比对用 LF 文件。Windows 自动 CRLF 检出时先运行生成器，或从仓库根目录对评审指定的提交执行以下命令，进入导出目录后保留原 $repo 再运行上述复核命令。

```powershell
$repo = (Get-Location).Path
git -c core.autocrlf=false archive -o ../review.zip HEAD docs/research/climateos-monitor-observation-001
Expand-Archive ../review.zip ../review
Set-Location ../review/docs/research/climateos-monitor-observation-001
```

## 输入与契约

[冻结目录](https://github.com/simon947161/eco-agent-system/tree/28f7bd44a88c36af3982595796ed4563728e17aa/docs/research/observation-validation/CLIMATEOS-OBSERVATION-VALIDATION-001)的 monthly.csv、summary.json、manifest.json 经 git cat-file blob 读取。adapter.py 的 HASH 是输入清单，index.html 的 payload 保存 v1 月表、四地汇总、格点、回执及哈希。保留原清单中的 seasonal 库存元数据，但不使用其观测。ERA5 哈希针对解压响应，SILO 针对压缩文件。SILO 时间戳为 #258 取回归档的时间，原始年度元数据在 #206。未复制原始档案。

按固定地点、月份、vintage 唯一排序，ERA5 的 era1–4 与地点顺序对应。SILO 至 1987-12 使用 silo-history，此后使用 silo。T_C、P_mm 为月均温和月累计，T90、P10 为临界值，SILO_mm、SILO_P10 单独计算。原 T_delta_C 和 P_delta_mm 相对中位数，界面 Δ 明确使用临界值。原始空字符串保留为空，非未知布尔假。joint 是冻结字面标志，图表计数另要求 eligible。MISSING 返回未知，零 P10 保留字面假并排除解释性判断。当前固定契约只接受完整 OK 快照，缺失、结构零或新版本均拒绝加载，未提供其他数据导入功能。

来源与修改声明见页面及 [DATA_ADMISSION](https://github.com/simon947161/eco-agent-system/blob/28f7bd44a88c36af3982595796ed4563728e17aa/docs/research/observation-validation/CLIMATEOS-OBSERVATION-VALIDATION-001/DATA_ADMISSION.md)。Contains modified Copernicus Climate Change Service information (2026), ERA5 via [Open-Meteo](https://open-meteo.com/en/terms). Neither the European Commission nor ECMWF is responsible for this use. No endorsement. [Queensland Government SILO](https://www.longpaddock.qld.gov.au/silo/). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，月值聚合、差值计算和图示改编，限本次非商业研究。
