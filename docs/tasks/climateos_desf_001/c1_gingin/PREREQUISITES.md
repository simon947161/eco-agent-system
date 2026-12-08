# 版本级先决条件与停止依据

| 检查 | 本轮观察 | 决定 |
|---|---|---|
| 数据许可 | 新DAS给CC BY4，固定PR214发布记录一致；本次发布页刷新超时 | 许可元信息通过，不能替代采集审批 |
| 版本 | 精确2025_v2路径、DAS哈希与PR214一致；PyFluxPro V3.4.21字符串 | 仅元数据同一性通过，不是完整文件或代码版本认证 |
| 深度/变量 | Sws_10cma/b:CS616,-0.10m,m³/m³,range0–0.25 | 点深支持已声明；禁止积分根区 |
| 土壤校准 | 未建立通道特定系数、日期和校准记录 | BLOCKED；不等于证明从未校准 |
| 传感器更换 | 其他仪器维护说明不能确定10cm传感器serial/epoch | BLOCKED |
| L3控制文件 | 没有版本绑定的Gingin控制文件/哈希；公开主树只有通用模板 | BLOCKED；不以模板冒充实际配置 |
| observed-only | QC变量仅long_name和units，无flag_values/flag_meanings；没有核准的校正/合并谱系 | BLOCKED；QC0和L3本身不充分 |
| 时间 | time单位days since1800-01-01 00:00:00.0、gregorian；全局Australia/Perth,time_step30 | AWST合理但实际编码与区间终点/日归属尚未证实，BLOCKED |
| 较大切片 | 新RELEASE要求独立审批，当前没有获批URL/索引/预算清单 | 不请求、不下载；先决条件未过，不跳级请求 |

直接来源：[Gingin2025_v2 DAS](https://dap.tern.org.au/thredds/dodsC/ecosystem_process/ozflux/Gingin/2025_v2/L3/default/Gingin_L3.nc.das)、[发布页](https://portal.tern.org.au/metadata/cf502362-4bed-4f6e-9f0d-ca039ba8c74f)。新DAS读取07:03:28.697–07:03:29.273UTC，118000字节，SHA256`dcf1cc224bb7a60f5b18cfe8737da626ad9e0dc52c4c2ae64686eaa5fc51dfad`。发布页新请求07:03:29.275–07:03:44.312UTC超时，无可用响应正文；后两目录请求未发出。文件755492606字节是先前目录元数据，不是本轮下载量。

供应方覆盖属性a=95%、b=94%；本轮不把它们转换成日可用率或完整事件数。仪器维护备注涉及EC、温湿度、土温、辐射、雨量、风及地下水，不能补全土壤水分两通道的校准和更换链。元数据中找不到记录只证明当前未解决，不声称全世界不存在记录。

公开[PyFluxPro仓库](https://github.com/OzFlux/PyFluxPro)本轮树标识`a930bf1be64bd83b5b49da002673b2320c6aca12`，完整返回231条路径，无Gingin路径；通用L3模板是`controlfiles/templates/L3/L3_ozflux.txt`。本轮没有将该主树当作V3.4.21实现，也没有执行外部代码。连接器不支持tags集合URL，git refs/tags返回404；这些工具结果不证明处理版本不存在。精简证据见[evidence/github_metadata_audit.json](evidence/github_metadata_audit.json)。

一次有界网页查找（Gingin Sws_10cma calibration control file；Gingin2025_v2 control；PyFluxPro3.4.21 timeQC）只给出发布页及其他站点/无关结果，没有建立所需校准记录。未将同名变量的其他站点文件当成Gingin证据。由于缺失先决条件及请求失败，已停止进一步外部科学调查；不穷举路径、不登录、不联系供应方。

结论：当前**不准入C1实测标签**，只是有条件选择了候选变量。事件假设既未通过也未被否定；原根区研究继续DATA_NOT_READY。精确逐门判断见[prerequisite_gates.json](prerequisite_gates.json)。
