# GTC-001 全球至地方环境科学接续研究

Issue #232。Research Draft only; map publication HOLD. 不合并、不部署、不改HEAT冻结模型；A$0。

索引：`BRIEF_ZH.md`（中文Slides报告）、`EXECUTION_RECEIPT.md`（运行回执）、`P0_A_RECALC_REVIEW.md`（固定归档复算）、`GTC_TELECONNECTION_REPORT.md`（真实中澳计算）、`MAP_UPDATE_HOLD.md`（地图诊断）、`DATA_ADMISSION_REPORT.md`（数据准入）、`GLOBAL_TO_LOCAL_MODEL.md`（L0-L6科学接口）、`RELATIONSHIP_MATRIX.csv`、`EVIDENCE_MATRIX.csv`、`SOURCE_REGISTER.csv`、`FOUNDER_ACTIONS_ZH.md`、`HANDOFF_TO_CHATGPT.md`、`NEXT_SESSION.md`。

标准库复现：
```powershell
python benchmark_era5_baselines.py --input input.json.gz
python gtc_validation.py
python gtc_teleconnection.py --offline
```
POWER原始压缩响应在同目录，`--offline`不发网络请求。归档SHA和来源见SOURCE_REGISTER。结果不是观测预测技巧/因果推断。
