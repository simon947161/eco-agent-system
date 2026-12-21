# Founder 简报｜SAT-OBS-001

## 1｜状态
产品目录、官方服务公告和适用边界已审计；无任何卫星样本下载或 API 查询。全部产品明确标为 BLOCKED、RESEARCH_ONLY、NOT_APPLICABLE 或 UNVERIFIED；没有 VERIFIED_CONNECTED。

## 2｜服务现状与替代
JAXA 2026-12-09 公告称 EORC 多项服务因未授权访问事件暂停，涉及 AMSR、EarthCARE、GSMaP、P-Tree 与 FTP。公告列出的 Earth API、G-Portal 可用，但本轮没查询。Earth API 的日/月 GSMaP汇总不等价于小时原生 GSMaP。

## 3｜数据科学边界
P-Tree SWR 是地表短波一项，不是 Rn。EarthCARE TOA 辐射通量不是地表能量通量。LST 不是 2 米气温。JASMES PTW 是整柱水汽，NDVI/WST 不等于蒸散或根区水分。AMSR 表层土壤水分不能替代根区探头。GEMS覆盖纬度不覆盖四个澳洲研究点；IMSR 尚未识别。

## 4｜HEAT / ClimateOS接口
卫星产品未来最多作为经许可、保留空间足迹、时间分辨率、质量与不确定性的环境边界证据。它们不能推导工业余热、冷却塔负荷、空调/冷库/热水系统流量或 COP，也不能改写冻结 HEAT 结论。注册表连接现有 Eco Engine/DESF typed Field、Relationship Explorer 和四站只读地图。

## 5｜本轮可复核执行
离线 JSON 注册表检查器验证了产品标识唯一、状态词典和样本 NOT_RUN 条件。测试只验证目录完整性，不验证卫星产品连通。无下载、无安装、无GPU作业、费用 A$0。

## 6｜后续准入
等待 EORC 服务恢复或经授权的官方替代途径；按产品逐项核对 licence、原生资产、时间覆盖、质量标志、缺失率和站点像元。之后选一个最小样本建立独立 read-only adapter，并与 AWS/雨量计/土壤探头做独立验证。不得静默替代或填补。
