# 中文简报 — ClimateOS Research Baseline v0.1

**快照：2026-12-13｜HOME-GPU-01｜费用：A$0**

本轮把 ClimateOS、Eco Engine、DESF、HEAT、WHH、WaterOS、CarbonOS、Relationship Explorer、EDGE、GTC 与 ClimateOS Box 的现有证据整理成基线包，状态标签区分 VERIFIED、EXPLORATORY、DESIGN、BLOCKED 与 FROZEN。它是研究验收快照，不表示所有模块已接通或部署。

## 核心发现

- P0-A 固定输入离线复算通过：24项汇总指标匹配，96条站点结果、100个空值保持一致。
- GTC 原置换检验有滞后错位，旧家族 p=0.0667 已撤回。修正后 NASA POWER/MERRA-2 的13滞后家族 p=0.3556；独立 NOAA PSL GPCP V2.3 有界复现 p=0.8605。探索性关联未通过本次多重检验，不构成因果结论；这也不否定其他研究模块。
- 均值权重和线性去趋势敏感性没有得到稳健显著关系。低频共同驱动、ENSO/IOD/SAM、负对照和真正样本外验证仍未完成。
- 四象地图当前数据工作流定时生成数据工件，但未证明网页运行时读取、正式发布目标/许可/写权限/回滚锚点均未核验，因此本轮保持 HOLD，没有部署。
- ClimateOS Box 定位为成熟硬件采购/合作/按需定制；自主研发聚焦开放接口、原始数据质量、边缘计算、Eco Engine、DESF 和地方决策支持。智测云联 ZC-QXZ-009 只作为待核对候选，不对未公开配置作断言。

## 验收与后续

PR #233 已转 Ready for Review，固定 HEAD 与复算日志见成果索引。尚缺该新 HEAD 的独立科学复审、PR所需审批/状态检查证据、地图发布门核验，以及 CMA 产品 id21 权利与覆盖范围确认。研究材料由独立 Draft PR 提交；不合并、不部署。请 ChatGPT 固定 SHA 独立回读验收，再由 Simon 决定 PR 与后续地图工作。

索引：[BASELINE_INDEX.md](BASELINE_INDEX.md)｜[证据矩阵](EVIDENCE_MATRIX.csv)｜[执行回执](EXECUTION_RECEIPT.md)｜[文章素材](ARTICLE_EVIDENCE_ZH.md)
