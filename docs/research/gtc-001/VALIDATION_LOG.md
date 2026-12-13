# 复算/检查日志（PR #233修订版）

- PR #233独立审查：ChatGPT为静态读取，未运行Python；意见为RESEARCH REVIEWED/FOLLOW-UP REQUIRED，不构成合并/部署授权。
- Codex independent retrieval/run: 固定c77e38bf4944e63f735647a7e340ebf8d94a9f68文件重新从GitHub读取到新隔离目录后运行；没有读取作者本地输出作为输入。
- 输入 SHA-256 `dff62ac6fa7e088e5d5ea970479cf7a3aba92d696c29ba6c237f9c13c5cb8e62`；`python benchmark_era5_baselines.py --input input.json.gz` 完成，24项冻结指标与CSV/JSON逐值相同。
- `python gtc_validation.py` 完成，96逐站行，100 null；日期键连续；ET0语义保留。
- NASA POWER两原始gzip hash核实；`python gtc_teleconnection.py --offline` 完成，540月、44 shift。发现并修复置换测试未按lag配对的实现bug；旧p=.0667撤回，新正确family p=.3556。
- NOAA PSL GPCP V2.3 12个cell-point CSV已实际下载（固定两框、1981-01至2024-03），标准库离线脚本完成519月复现，42 year shifts；lag+2 RR=1.3464，family p=.8605。结果、raw片段、hash manifest均已保存。
- 等权/余弦面积近似与简单线性去趋势敏感性已完成；没有观察到校正后的显著结果。残余：没有ENSO/IOD/SAM或显式低频共同驱动控制，也没有真正样本外预报。
- NASA POWER官方项目目录说明免费且无使用限制，并请求引用；GPCP许可明确免费使用、要求copyright/acknowledgement及数据/论文引用。引用记录见GPCP_REPLICATION.md。
- 不涉及部署、CFD、HEAT模型运行、GPU、软件安装、费用或Council数据。
