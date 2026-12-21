# ChatGPT验收交接 — ClimateOS Research Baseline v0.1

请固定回读本PR HEAD；不要把当前PR #233旧头部的COMMENTED静态意见当作最新科学批准。验收点：

1. 检查PR #233 HEAD `54849da9952d12d58d69a92208cecb1e2bff8205`更正后的family-wise置换代码，特别是观测、每滞后null都对齐B[i+lag]；确认撤回p=.0667。
2. 静态日志与新隔离目录运行分开陈述。P0-A 24 pooled/96 site/100 null输入和SHA重现；GPCP 12 CSV及SHA可离线复算。不要称本次ChatGPT执行Python。
3. 检查GPCP免费使用/CC-BY条件、GPCP版权/引用、NASA POWER引用记录；检查原始许可已清楚，非Council数据。
4. 统计：家庭校正p=.3556 (NASA)及.8605 (GPCP)；单lag bootstrap区间是描述性且未作13项校正；42/44移位分辨率很粗。判断低频common driver、ENSO/IOD/SAM、负对照、出样本是否应作为残余研究门。
5. 核实系统状态目录链接和状态分类；避免将draft PR、open issue或设计文档描述为已合并部署。
6. 评估地图HOLD的许可/目标/写权限/回滚证据；此基线未授权地图部署。
7. ChatGPT可在科学验收后根据`ARTICLE_EVIDENCE_ZH.md`起草面向人的文章；它只是经核验素材，不是可发布的宣传稿。Simon做最终发布决定。

本任务停止在阶段验收，不自动启动新研究或部署。
