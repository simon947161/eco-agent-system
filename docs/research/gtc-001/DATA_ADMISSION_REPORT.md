# 中国与全球数据准入核查

|资源|现状|状态/缺口|
|---|---|---|
|既有ERA5四站归档|精确复算完成；有效值结束11-24/25|已执行；非预报/非站点实测|
|NASA POWER/MERRA-2|两个区域API响应已保存并计算|完成探索；单产品、区域框为代理|
|CMA第一代逐月`NAFP_CRA40_FTM_MON`|官方目录：T574约34km、全球、1979起，6小时/日/月，204变量；注册用户|元数据可核；许可/API/小样本尚未获准接入|
|CMA-RA V1.5逐小时`F.0049.0008.R001`|10km、1979-2024、标题称全球；范围字段写中国|与第一代月产品不同；澳洲覆盖不明、需注册|
|用户SPA id=21|公开页面无法解析确切ID|BLOCKED；不得用其他产品替代|
|GPCP/GPCC/ERSST/ERA5-Land/JAXA/GSMaP/JASMES/AMSR/EarthCARE/GNSS|已有环境研究文献目录，但本轮未下载或接入这些产品|需产品、权限、许可、尺度和预算复核|

CMA链接：CRA月 https://k.data.cma.cn/mekb/?dataCode=NAFP_CRA40_FTM_MON&r=data%2Fdetail；V1.5 https://k.data.cma.cn/mekb/?dataCode=F.0049.0008.R001&r=data/detail；两者不可混称。官方手册指出日/月可由更高频数据聚合。公开元数据未能证明匿名API、再发布许可或id=21身份。
