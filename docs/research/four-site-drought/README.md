# ClimateOS 四站干旱诊断｜P0

这是 [ClimateOS 多变量耦合研究 #150](https://github.com/simon947161/eco-agent-system/issues/150) 的区域案例，沿用 [#122](https://github.com/simon947161/eco-agent-system/issues/122) 的四个代表点。它把同一日期的气象收支、低值时段和土壤响应放在一起，让自动报告能说明变化及其证据边界。此目录中的四点 ERA5 回算是一个独立模型来源。DELL-DORA 的本地滚动预报与现场记录不进入公共 GitHub。

## GitHub 是可重放入口

- 人和 bot 从此目录阅读规则、实跑回执、中文报告和图表。`runs/2026-12-02/` 是首轮固定快照。`input.json.gz` 包含归档响应文本、请求参数和输入哈希，仓库副本可离线重放。
- 拟议 Actions 流程在 PR 检查中用固定快照复算。工作流经审批进入默认分支后，可手动运行，也可在每周一澳洲东部时间 07:17 AEST / 08:17 AEDT 左右刷新。运行摘要和完整产物由 GitHub 保留，产物保留 90 天。供长期引用的正式批次通过独立 Draft PR 入库。工作流只读仓库，不直接提交输出到 `main`。
- Bot 读 `diagnostics.json` 和 `receipt.json` 后才生成解释。输出依次回答根区变干/回湿与变化量、收支两项的贡献、弱风少雨反例、气压/露点/VPD等线索，随后列独立观测缺口。`DATA_NOT_READY` 是一种可见运行结果，禁止用前次报告冒作本期结果。没有模型 API Key 和付费依赖。

```bash
project=docs/research/four-site-drought
python3 -m unittest discover -s "$project" -p 'test_*.py' -v
python3 "$project/diagnose.py" \
  --input "$project/runs/2026-12-02/input.json.gz" --output /tmp/climateos-drought-replay
python3 "$project/diagnose.py" \
  --as-of 2026-12-02 --recent --output /tmp/climateos-drought-refresh
```

## 科学和证据规则

- 来源是 [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) 提供的 **Copernicus ERA5** 模型再分析。归档响应的实况含义以源元数据为准。模型原网格约 0.25°，气象产品中的坐标为代表点请求，返还坐标与海拔保留在回执中。数据采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，研究用接口按 [Open-Meteo 使用条款](https://open-meteo.com/en/terms) 访问。归属：包含经 Open-Meteo 提供的 Copernicus Climate Change Service ERA5 数据，已作日期对齐和诊断处理。
- 时间基准固定 UTC 日，四点使用同一个满足核心完整性的截止。降水为总降水，包括可能的固态水当量，轻风取日均风 <10 km/h，少雨取日量 <1 mm。零保留，空值保留；风向为气象来向。近 28 日用两个不重叠窗口，显示 `Δ(ET₀−P) = (ET₀新−ET₀旧) + (P旧−P新)`。根区 0–100 cm 用两个不重叠 7 天均值评估最近方向。初试“近期”方向筛查阈值为 ±2 mm。近 84 日少雨分组是描述性筛查，日历窗口和样本数入账。
- 开始时长档请求遭遇 HTTP 429，固定回放版使用明确标记的 `recent_only` 口径，不能判断相对于多年正常季节的旱情程度。长档模式可以采用 2016–2025 同季 ±15 天参考，每个百分位至少需要 150 个有效样本。此短基准和重叠历史窗口不用于置信区间、长期旱情等级或预报准确率声明。
- 气压、风、VPD、温度、日照是可能共同变化的线索，两个收支项仅解释指数的算术构成。要区分驱动，下一轮按事件对齐，并按初始水分、辐射和季节匹配相近控制段，核验高压少雨、静风干化与强风干化是否重现。排除样本不足情况并报告反例；用独立雨量站和地区内土壤实测或可追溯参照验证。格点再分析可支持筛查，自动灌溉、地块施工、干旱预警和永久性旱地形成判定需要额外证据。
- 背景：Parker et al. (2021), *Flash drought in Australia and its relationship to evaporative demand*, [DOI](https://doi.org/10.1088/1748-9326/abfe2c)。此 P0 指标与该研究或澳洲气象局的正式快旱指标并不等价。

## 四地水分地图

将 `ClimateOS_Four_Site_Water_Map.html` 下载到电脑后双击，可离线播放本批 84 个 UTC 日。网页由 `build_viewer.py` 核验数据哈希后从 `viewer.html` 构建。四格使用统一时间游标和同指标同尺度曲线。方位小图来自四地代表坐标，格内线稿为地形示意。画法和操作参考了 [Inkline Town](https://github.com/SandroMaglione/inkline-town) 和 [ClimateOS《工厂的一天》#194](https://github.com/simon947161/eco-agent-system/pull/194) 的共享时间状态。

```bash
PYTHONDONTWRITEBYTECODE=1 python3 "$project/build_viewer.py" \
  --run "$project/runs/2026-12-02" --output "$project/ClimateOS_Four_Site_Water_Map.html"
```

厄尔尼诺面板保留对应本版的 [BoM 2026-11-24 海洋更新](https://www.bom.gov.au/climate/enso/wrap-up/archive/20261124.archive.shtml) 和 [2026-12-01 热带更新](https://www.bom.gov.au/climate/tropical-note/?cid=010tw05)。公式不会把海洋指数接入土壤状态，也不使用 ENSO 解释单站事件因果；日期更新后须另行核对同期通报。每个成功的 Actions 批次会同时生成可下载、可离线查看的页面。

### 看板每日更新

Site 读取 GitHub 的 `data/climateos-four-site-daily` 分支中的 `docs/research/four-site-drought/live.json`。历史使用四地共同完整日和近 84 日数据，嵌入可追溯的原始压缩输入与回执。近期天气另取 Open-Meteo Forecast API 当前模型估计，保留对应时刻。ERA5 通常约延迟五天。每天检查不等于每天新增，来源未推进或中断时保留上一次有效批次并显示状态。直接双击下载版仍可离线使用随文件固定的历史窗口。

运行者用本目录的 `refresh_daily.py` 生成更新，先从上述数据分支读取现有 `live.json`，再将其作为 `--previous` 执行。通过 GitHub 已授权的写入工具以读取到的 blob SHA 作版本保护，完整替换同一文件。Git 提交保留每日版本，页面打开或点击「检查最新一批」时读该文件。无需手动改站点，也不需要 Windows 主机在线。

```bash
python3 "$project/refresh_daily.py" --previous /path/to/live.json --output /path/to/next.json
```

每次写入后回读 GitHub 文件，验证当次 `checkedAt`、`archiveStatus`、`history.cutoff` 和 `weatherStatus`。若当天已发布则跳过重复写入；遇到 SHA 冲突重新读，禁止覆盖更新的批次。研究逻辑、Site 源码和既有工作流都不由定时任务改写。

Site 的后台日程设置受账户任务额度限制。独立 GitHub 工作流 `four-site-water-map-refresh.yml` 提供备用的悉尼时间 08:40 每日更新，仅在进入默认分支后生效，且写入目标固定为数据分支的 `live.json`。在默认分支启用后只保留一种每日写入方式。
