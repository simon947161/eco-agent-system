# EcoSignal v0 • HYPOTHESIS

可选只读旁表，一行一个观察窗 × 单一分类群 × 单一指标，主键 observation_id。字段名如下，除特别说明均必填。跨表绑定见 [依赖](DEPENDENCY_REUSE_MAP.md)。

字段 | 类型及规则
---|---
observation_id, site, taxon | 唯一不透明字符串、四地粗粒度枚举、分类名或 unknown
event_start, event_end, available_at, timezone | UTC ISO 区间 [start,end)，end ≤ available_at，另存 IANA 时区用于当地日界和夏令时
sensor_type, effort_s, range_m | 类型、有效秒数、估算半径可空。无努力量则缺测
metric, label, value | species_detection、call_activity、phenology、behavior 分行。标签允许 unknown。活动为事件数，强度按有效小时换算，另三项用标签，value 可空
probability, calibration, uncertainty | 0–1 或 null，校准版本或 uncalibrated，区间与方法或 unknown
weather_ref, noise_db, quality | 版本化气象键、背景噪声可空、pass/reject/unknown
observer_type, validation | human/model、pending/confirmed/rejected，不存人名
source, version, license | 可核对来源、版本、逐项许可。未知隔离
missing_reason, privacy, coordinate_sensitive | 无缺失用 null，缺测填原因。restricted 或敏感标志 true 禁止输出

接入前先做上述校验、去重、权限筛查。只保留已核准且有效的观测，窗口终止及气象和生物实际发布时刻均不得晚于 cutoff。按 site 和共同 UTC 支持窗连接，保留来源及缺失掩码。未检出只在有努力时记 0，不能解释为不存在。占域概率须另行建模。

eco.py 只演练投影。键 (site, day) 映至 (二值热指标或活动指标, 发布日)，目标另表 (site, day+1)。整数为虚构 UTC 日，缺失剔除、晚到拒绝。没有生产解析器。
