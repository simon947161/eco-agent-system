# 验证范围与复现

从本目录运行 `python validate_package.py`。只用Python标准库，不联网、不安装依赖、不读整段环境观测、不拟合模型。`--write-result`可保存本次结果；原交付结果在evidence/package_checks.json，SHA256清单在evidence/manifest.json。

检查包括：从原样2793字节响应重新解析16个水分值和16个QC值，重算min/max/mean及30分钟间隔；匹配记录/响应哈希；检查原协议门槛、P2-B关闭、零准入、来源/证据关联、HEAD没有伪造内容哈希、登录重定向参数已脱敏、读取上限、A时间比例、ACK时序、文档链接与完整交付清单。

原样样本与派生JSON为同一证据的两种表示，二者校验一致不是两个独立来源。元数据哈希用于绑定所读响应，不证明供应方陈述真实；完整历史数据、土壤校准、观测mask、事件独立性、模型技能全部未验证。HTML全文/PDF不提交，HTTP请求URL、获取时间及字节哈希供以后重查；活动网页变化须产生新证据，不能覆盖本次快照。

实际样本署名及许可见[DATA_ATTRIBUTION.md](DATA_ATTRIBUTION.md)。本轮未运行模型，故无RMSE/预测增益/生态效果结果；P1既有等值线零增量结论不变。GitHub远端树逐文件blob哈希、Draft状态及冻结HEAD的回读在发布后另记PR/#210完成回执。
