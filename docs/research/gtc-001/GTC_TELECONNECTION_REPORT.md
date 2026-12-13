# 中澳降水同步：数据计算与统计纠错

NASA POWER/MERRA-2真实月降水 API 原始回复在本 PR 保存。黄土高原代理框34–40°N/104–112°E与Southern MDB代理框32–38°S/140–148°E；矩形不是正式边界。1981-01至2025-12，每框540个月/169格，缺月0。单位按mm/day月均率乘实际日历月长转mm/month，再作cos(latitude)面积近似加权。

事件定义不变：每区域每个日历月，1991–2020参考期的p20阈值；干月是一个月降水低值，不是灾害或长期干旱。扫描B相对A的-6..+6月；2000年块bootstrap用于逐lag描述性区间；44个非零整年循环位移检验全滞后max |log(RR)|。

## 更正记录

本PR初始版本的置换统计量有配对错误：观测量使用B[i+lag]，而置换最大值将所有滞后都按B[i]计算。早先报告的 family-wise p=.0667 **撤回作废**。固定输入和 observed lag计算仍正确；修复后每一置换lag均用同一时间配对规则。

NASA POWER 540月全期：lag0 RR=0.9705 (95%描述区间 [0.607582, 1.363636]); lag +2 RR=1.4987 (95%未作13项校正的描述区间 [1.102852, 1.874564]);正确max-stat family-wise p=0.3556 (44 shifts)。统计结论：该设计没有确认跨滞后稳健关联。

独立产品GPCP V2.3同框/共同期1981-01至2024-03 (519月)：lag0 RR=1.1353，lag+2 RR=1.3464，正确max-stat family p=0.8605 (42 shifts)。不支持原+2峰是跨产品稳健结果。GPCP为卫星-雨量计融合产品，不等于独立站点真值；两产品的上游资料也不能视作统计完全独立。

已检验共同期等权/余弦纬度权重及线性去趋势敏感性；统计细节见CROSS_PRODUCT_SENSITIVITY.md。月内季节性通过逐历月阈值处理；整年循环置换保留各序列内部顺序但检验分辨率有限。仍未控制ENSO/IOD/SAM或明确建模低频共同驱动；不做因果主张。

NASA POWER API及引用：https://power.larc.nasa.gov/docs/services/api/temporal/monthly/ ，https://registry.opendata.aws/nasa-power/ 。GPCP来源及归因见GPCP_REPLICATION.md。
