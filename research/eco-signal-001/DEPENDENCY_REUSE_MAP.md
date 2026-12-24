# 只读复用边界

2026-12-24 通过 GitHub PR headRefOid 和该 ref 的 Contents API 读回下列片段。下表是设计约束，未导入未合并代码。main 无已识别 DogSignal 路径。

任务与 PR | 固定 SHA | 读回路径和采用的约束
---|---|---
#230 / #231 | ce26645cc10e163de149575b2a1d789091d2ef32 | docs/research/climateos-earth-monitor-001/README.md 归档 ERA5 基线，126 天短季节不能代替跨季独立观测
#232 / #233 | 54849da9952d12d58d69a92208cecb1e2bff8205 | docs/research/gtc-001/README.md 已撤回旧 p 值，置换须匹配目标滞后，采用读回新头
#210 / #215 | e30d6b458d579cb1bb101b2e293a26110957180b | docs/tasks/climateos_desf_001/c1_gingin/README.md 先验材料不足时沿用 EMPIRICAL_NOT_COMPUTED，保留 null
#216 经 #219 / #222 | 68409f90deeeb718609eabe8f2440db5c3e3eea7 | docs/research/resilience-p1/contract_bridge.cjs 严格键集合 schema/dependencies/provenance/cutoff/checked_at/state_json/state_sha256。独立旁表，禁止向冻结视图注入字段
#150 / #152 | cf91e4a061341bc33d16400bcf4c6a2c2817aa65 | cczps_lite/integration/earth_system_coupling/models.py 沿用 TimeSupport 起止和 local_clock 语义，合成时钟隔离，不添加传递系数
#122 / #206 | c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8 | docs/research/four-site-drought/diagnose.py 的 SITES 名称与 p1/context_data.py 的 ERA5 小时 precipitation、temperature_2m。按可用时间聚合后只读连接，不复制坐标

不改地图、引擎、HEAT、生产、工作流或其它分支。跨版本运行兼容性未验证。
