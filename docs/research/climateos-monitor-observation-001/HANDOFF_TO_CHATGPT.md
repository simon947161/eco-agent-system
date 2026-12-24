# CRP · CLIMATEOS-MONITOR-OBSERVATION-001

- 知识：#258 [独立复核](https://github.com/simon947161/eco-agent-system/issues/258#issuecomment-8029701843)限定历史再分析用途。数据契约与离线命令见 README_ZH.md。
- 想法：将判定与连续差值并排，优先核对 Tumut 边界与 Batlow 相等案例。
- 愿望：评审者可脱网逐月检查两种雨量产品及原始来源。
- 依据：基准期与验证期角色不同，产品空间尺度与日界不同。字面联合真还要通过资格检查。
- 决策：固定 v1，只读、默认 OFF。未来如单独获批，可向隔离阅读器传入经验证的 version、pin、hashes、sources、sites、cells、rows、stats，验证失败保留原视图。回滚为关闭入口并弃用副本。本轮无生产接口。
- 开放问题：独立站点授权、历史迁站、质量控制、共同输入与高程代表性尚待核验。
- 下一步：以 #260 完成评论中的完整 HEAD 对照 Draft PR，独立核查范围、哈希、全部分类、浏览器与窄屏可读性。等待 ChatGPT 科研、工程、交互验收及 Founder 另行决定。不得自行合并或启动 P3。
- 关键词：ERA5、SILO、T90、P10、Tumut、NOT_ASSESSED、PRODUCTION_HOLD。
