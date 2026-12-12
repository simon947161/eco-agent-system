# Founder 简报｜环境计算系统 A/B

## 1｜结论
ClimateOS 可沿现有 Eco Engine + DESF + Relationship Explorer + 四象地图接入环境证据，不需新建三套系统。本轮完成离线准入原型与来源核查。没有真实 GNSS 样本、Vernier 推理或卫星观测接入。

## 2｜工作包状态
- A VERNIER-AU-001：PARTIAL / RESEARCH_ONLY。核对官方论文、仓库和模型卡。原权重使用北美 HRRR，澳洲能力未验证；误差改善为原域结果。资源超本机安全余量，未下载、推理或训练。
- B ATM-WATER-001：PARTIAL / BLOCKED_SAMPLE。GA 文档核实 RINEX、COST 及 ZTD/PWV 条件；本机 DNS 查询被系统拒绝（Access is denied），因此无法验证端点连通，未取得真实 ZTD，也未计算 PWV。
- C SAT-OBS-001：PARTIAL / BLOCKED+RESEARCH_ONLY。JAXA 12月9日公告列出多个 EORC 服务暂停；Earth API/G-Portal 是候选回退，未读取样本。

## 3｜本机边界
RTX 5060 8,151 MiB，检查时占用约 2,555 MiB；Python 3.14.4，没有 CUDA 编译器、WSL 或科学计算包。RAM 读取被拒。Vernier 示例约需 6 GB 显存，而当时空余约 5.6 GiB；不启动推理。新增数据下载 0 bytes，费用 A$0。

## 4｜执行证据
标准库准入模块和五个测试，只使用 SYNTHETIC_TEST 夹具，检查缺字段、单位、UTC、非有限值和错误状态。测试通过仅验证数据结构门，不代表科学产品接通。没有真实网络样本成功。

## 5｜HEAT-001 交接
冻结 HEAT 文件/PR 版本已记录。SWR不等于净辐射；LST不等于气温；PWV不等于降雨或蒸散；表层土壤水分不等于根区水分。卫星、GNSS和区域气象均不能反推设备功率。未来只可在另行审批后提供边界数据，不改冻结 P1/L2、全球热量争议或既有结论。

## 6｜统一系统
数据源适配器 → UTC/单位/空间支持/许可/来源/质量/不确定性契约 → QC 准入 → Eco Engine Field → DESF ModelPort → Relationship Explorer → 四站只读地图。缺失保持 null；替代源不得静默填补；AI 残差需经澳洲独立站点及时间留出验证。

## 7｜后续待决
是否授权受限 GA 样本诊断与获取；确认 AWS/雨量基准和独立验证方案；复核 JAXA 服务恢复与产品许可；评估 Vernier 的隔离 Python/CUDA 环境。当前未修改 HEAT、生产地图或 staging HOLD。
