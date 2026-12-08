# P2-A 执行回执与实际检查

执行者：Codex。日期2026-12-08 AEDT。任务入口为[RELEASE](https://github.com/simon947161/eco-agent-system/issues/210#issuecomment-7502705272)；执行前[真实ACK](https://github.com/simon947161/eco-agent-system/issues/210#issuecomment-7502739948)时间2026-12-08 02:01:35 UTC（13:01:35 AEDT）。半天按保守4小时上限执行；增量付费A$0。完成时间和固定远端HEAD由独立Draft PR正文及#210完成回执给出，避免提交文件自指HEAD的循环。

## 范围与产出

独立分支 `research/climateos-desf-001-p2a-210`，父提交 `9eb7577e145e76161f9f1cd8509348b19c2904cc`。本次新增文件仅在 `docs/tasks/climateos_desf_001/p2a/`。本地为独立暂存目录，通过GitHub Git-data API建树和提交，不切换或清理既有工作区，不创建第二套采集器/平台。没有编辑P0/P1或PR187冻结分支。

产出14类来源、26个候选站、四地覆盖判断、根区亏缺单一端点、M0–M4验证方案、未授权的P2-B门槛、中文简报、Conversation Radar和可离线复查的证据/包检查。科学结论：**DATA_NOT_READY / SCIENCE_PENDING**。设计完成不等于科学验证通过。

## 实际运行的检查

以下命令在独立暂存目录执行；提交中的脚本副本位于 `evidence/tools/`。Python为主机现有Python3.14，不安装依赖。网络调用只有公开GET和FF正常匿名区域偏好POST，无账户登录、付费API、私有数据、外联或观测档案下载。

```powershell
python .\inspect_public_metadata.py
python .\inspect_public_metadata.py 'https://www.oznet.org.au/mdbdata/jsonMap.json' 'https://www.oznet.org.au/mdbdata/jsonData.json'
python .\inspect_ff_navigation.py
python .\inspect_ff_navigation.py riverina murray southeast
# 六个无区域会话的SoilMoisture URL探测见http_inspection.json；随后以正常匿名会话核实。
python .\build_admission.py
# 从交付包目录：
python validate_package.py --write-evidence
python validate_package.py
```

`build_admission.py`为本地离线整理步骤：从已取得的网页提取ID/坐标/深度，并将公开文档中的OzNet表格转录为规范记录；不拟合、推演或评价真实模型。交付的stations.json与来源/页码足以审查转录；距离与门槛由离线验证器复算。完整原始页面不公开复制，避免携带匿名会话token、第三方大段文档或未经确认许可的当前读数。保留响应哈希、URL和检索时间；动态网页哈希在下次访问变化并非证据失效。

| 实际检查 | 结果与限度 |
|---|---|
| GitHub固定参考回读 | P0/P1/四地和独立审查均按固定SHA引用，未重跑既有实验 |
| 初次Python公网读取 | 3个域名在沙箱DNS解析失败；按已授权公开读取范围提升网络权限后成功，不涉及自动审批拒绝 |
| FF列表 | 四区域选项数25/19/65/4；列表本身不证明历史覆盖 |
| FF当前显示 | 6个无区域会话请求HTTP500；正常匿名区域会话均读取成功，仅检查当前展示和深度，不把错误解释为站点缺测 |
| FF地图 | Riverina25/Murray19条记录；South East25秒超时；未推断Bookham坐标 |
| FF详情 | `/Probe`返回通用区域页面，不能证明对应所请求站点，未用作逐站校准证据 |
| OzNet档案索引 | jsonMap2062字节读取成功；jsonData超过512KiB限额，在524289字节哨兵处停止，未保存/解析完整目录，未读取季节Excel |
| CosmOz元数据 | 31392字节、34条站点记录；筛选4个区域候选，公开摘录排除设备通信标识 |
| 距离计算 | A1→Batlow4.52km，A5→Tumut14.34km，K14→Wagga12.65km；球面近似，仅筛查 |
| 包与拒绝门测试 | 实际结果见[evidence/package_checks.json](evidence/package_checks.json)，包含失败输入拒绝、链接/哈希/支持复核；不是真实科学验证 |

## 资源与停止条件

每次脚本读取上限524288字节（额外1字节仅用于超限侦测）；FF正常区域地图可能包含区域当前快照，未请求历史序列。web工具另读取公开文档及搜索结果，其传输字节不能由Python收据计量；不宣称这里的保留响应字节是完整网络流量。所有本地数据处理为小型JSON/HTML/文档校验；没有启动运行时、真实模型、GPU任务或并行计算。

包检查的进程CPU、墙钟、Python跟踪分配峰值记录在检查JSON，**仅覆盖包检查，不代表整个会话的RAM或CPU**。完整资源限制为半天和A$0，本次均未触及；实际完成耗时由ACK与最终GitHub回执时间核对。遇到元数据索引大小限制已中止，没有自动扩容。

## 未完成的科学前提与下一步

独立剖面权利、精确历史文件/字节、校准/维护/管理记录、逐层缺测、时点可用性、空间代表性/拓扑和足量独立事件仍未核实。P2-B exact_input_bytes和exact_calendar_splits为NULL；选定文件空、授权下载0。候选资源上限100MiB输入/50MiB输出、30CPU分钟、2GiB内存、120墙钟分钟只是未来待审上限，不构成执行授权。不得合并、部署、继续P2-B或修改冻结工作。
