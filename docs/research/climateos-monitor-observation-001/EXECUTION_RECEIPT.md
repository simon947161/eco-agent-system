# CLIMATEOS-MONITOR-OBSERVATION-001 · 执行记录

[真实 ACK](https://github.com/simon947161/eco-agent-system/issues/260#issuecomment-8029971549) · HOME-GPU-01 设备角色对照本地基线。2026-12-24 UTC 从 10:35 保守计时，10:41 已完成导出测试及交付准备，最终时间与完整提交号由 [#260](https://github.com/simon947161/eco-agent-system/issues/260) 完成评论和 Draft PR 外部绑定，避免提交自引用。截止 14:35，CPU，新增 A$0。RESEARCH_ONLY / PRODUCTION_HOLD / 独立站点 PARTIAL，等待独立验收。

origin/main 与 git ls-remote 均为 5b595995bd49403b403b420ef7e26fa664353e89。独立干净 worktree，research/climateos-monitor-observation-001，仅新增 docs/research/climateos-monitor-observation-001/。核对根 AGENTS.md、AREP 01–14 和项目文档，基线无嵌套 AGENTS。#258 验收和 #259 的 DATA_ADMISSION、PREREGISTRATION、SCIENCE_REPORT、MONITOR_INTEGRATION_SPEC、EXECUTION_RECEIPT 与三份输入用于核对。只读参考按该 spec 路径核对，未修改。

- ce26645cc10e163de149575b2a1d789091d2ef32 SOURCE_REGISTRY.csv 的 ERA5 使用边界
- a4c360f9b5a2699f7739b8dacc44983df9e07f5b evidence.schema.json、layer_registry.json 的版本与地点
- d99b035bdceb7a3daaba66c7885d71f04be50586 contract.js、adapter.js 的坐标、收据与离线呈现

## SHA-256

固定 #259 28f7bd44a88c36af3982595796ed4563728e17aa，未重取气象数据或重跑原始日值处理。

文件 | SHA-256
---|---
monthly.csv | cf7a7a840d2903a94a25fd766d707cfe5cd5ad4da604f101a0a80e00fefb36fb
summary.json | 07cd4a46cc99c025badd8efaa42136ecb7d4b038827561cfe9e7425619c0e8bb
manifest.json | b249a51e0dcb11169ca8e04d5ab28fefe55631ec05970b81ec4b5b07baaf6904
index.html (LF) | a98009c176c56d7061aac8bfde2a4f74936020e53bc7e62c570ac91e83d5a18b
desktop.png | b178a6147899f9d23711b071bef52d3ab877da6d627b010e25e6dae46bb0926e
compact.png | 8290a10b9e12fff9f525a0c6d918cb50ce158a125a082d71d57f62c27cc82514

## 复核记录

用 git write-tree 和 git -c core.autocrlf=false archive 导出已暂存的五份程序与页面，在独立解压目录执行。$repo 为原本地对象库。Python 3.14.4、Node 24.22.3、Chrome 159.0.8154.113。

命令 | 退出码 | 结果
---|---|---
python -B test_adapter.py $repo | 0 | 4/4，0.405 s。固定输出逐字节一致，异常输入拒绝、相等/零/缺测/基准排除、2,208 行全部阈值与 480 行标志重核，事件集合、差异表、三条敏感记录与汇总一致
python -B adapter.py $repo | 0 | 上表 HTML 哈希复现
node browser.mjs | 0 | 见 browser.log 与两张截图。1440×1000、390×844 首屏宽度及图中文字检查，鼠标跨年、地点、事件、筛选、证据、反例，键盘移动月份，选择框用 DOM change 事件，未捕获页面网络请求或脚本错误

初次 Edge 调试端点超时退出 1，改用已有 Chrome。未安装依赖。窄屏为模拟视口，未验证实体手机、其他浏览器、屏幕阅读器或所有状态的视觉排版。边界异常仅单测，真实快照无缺测或结构零。区间与冻结汇总对照，未重新抽样。未跑无关生产系统测试、线上服务或独立站点核验。无合并、部署、生产接入或 P3 操作。
