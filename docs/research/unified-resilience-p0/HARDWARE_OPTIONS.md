# 硬件、网络与成本备选研究

研究日期：**2026-12-09 AEDT**。以下是公开网页读取时的 AUD 标价/厂家规格，不是报价承诺、采购批准或 GPU01 实测。配送、地区库存和售后条款需未来复核。实测墙上功率：**0 项**。所有选型均须现场负载、供电插座、设备兼容性及责任人准入。

## UPS：把 GPU 与网络/边缘负载分开

| 候选 | 厂家电气/管理信息 | 续航依据与不足 | 价格、维护及判断 |
|---|---|---|---|
| CyberPower CP1600EPFCLCD AU | 1600VA / 1000W；纯正弦、active PFC、AVR；6个AU电池/浪涌插座；IEC C14输入；USB HID；厂家列RCM | 半载500W **9.7min**、满载1000W **2.6min**。完整曲线未成功提取，不能推算GPU01实际续航 | [Umart A$459](https://www.umart.com.au/product/cyberpower-systems-pfc-sinewave-series-1600va-1000w-tower-ups-cp1600epfclcd-78324)；2年产品/电池保修；RBP0142可更换电池，澳洲替换价未确认。GPU候选，**HOLD**。[厂家规格](https://www.cyberpower.com/au/en/product/sku/cp1600epfclcd) |
| CyberPower CP900EPFCLCDa AU | 900VA / 540W；纯正弦、PFC、AVR、USB；AU版6插座中 **3电池+3仅浪涌**；厂家列RCM | 270W **7min**、540W **1min**；不是20–40W网络负载续航证据 | [Umart A$299](https://www.umart.com.au/product/cyberpower-pfc-sinewave-series-900va-540w-10a-tower-ups-with-lcd-and-6-au-outlets-cp900epfclcda-59565)；2年产品/电池。在线规格RBP0007与2023AU资料RBP0051有版本冲突；必须核实实际型号修订。[厂家](https://www.cyberpower.com/au/en/product/sku/cp900epfclcda)、[AU资料](https://www.wagneronline.com.au/attachments/CyberPower/CP900EPFCLCDa_CP1500EPFCLCDa.pdf)。网络/Box较高兼容性候选 |
| Eaton 5E900UIAU | 900VA / 480W；2个AU插座、AVR、USB HID自动关机；厂家列RCM及相关IEC标准；12V9Ah电池 | [厂家曲线页面](https://eg.eaton.com/ups-battery-runtime/en-au/5E900UIAU)可打开，但交互曲线没有取得可验证的具体负载点。波形及active-PFC匹配未由本轮主要来源确认 | [Scorptec A$119促销 / 常规129](https://www.scorptec.com.au/product/ups/ups/104877-5e900uiau)，标示2年；电池更换资格/费用待确认。仅作为低成本网络情景，**不据此选择GPU UPS**。[厂家](https://www.eaton.com/au/en-gb/skuPage.5E900UIAU.html) |

CP1600网页有续航图/资料入口，数据表接口本轮不可访问；Eaton图需要交互数据。本报告仅采用可读的厂家半载/满载点，未宣称完成全曲线验证。CP900与CP1600的不同电池/插座版本不得混用。厂商“RCM”列示不是本执行的认证审计；未来核对AU SKU、责任供应商、插座/线缆额定值及原厂更换程序。[ACMA标签说明](https://www.acma.gov.au/step-5-label-your-product)。本轮无拆机、电池作业或电气操作。

**负载选择规则（建议，未实施）**：未来由Owner用现有合规插座功率计记录普通工作负载的墙上W/VA及峰值，不做压力测试；同时读取PSU已有资料、设备总量和关机所需时间。UPS同时满足W及VA上限，并预留合理余量（初步30%，需按瞬时负载确认）。USB能够识别不等于自动关机已验收；驱动、权限、Linux工具支持及掉电通知必须在独立批准后验证。

**短停电与长停电**：短停电首先保证事务落盘及网络缓存；GPU不应依靠小型UPS继续长时间计算。厂家500W的9.7min若作“70%老化/温度折减、2min关机余量”的示例，则可等待约 **4.79min**；1000W点相同计算为 **0min**，不满足该设计余量。这两个假设不是厂家保证。低负载效率并非线性，禁止用电池铭牌Wh÷W冒充续航。网络/Box拟定30–60min目标，实际是否达到仍未知。长停电转入缓存/离线或有条件蜂窝，最终安全关机；恢复后先检查存储、时间和供电稳定性，再允许计算。BIOS AC来电恢复只记录现有状态，本轮不修改。

## NBN FTTP 与蜂窝备援

FTTP需要NTD、电源、路由器/交换机全部有电。现有NBN电池备份是否存在、是否健康均未知；[NBN停电说明](https://www.nbnco.com.au/learn/what-happens-in-a-power-blackout)中的约5小时是特定既有FTTP备电条件，不覆盖路由器或上游网络，储备模式可能需要人工操作。不能承诺无人值守5小时或网络永不断。将NTD和路由器置于单独UPS，可避免GPU耗尽其电池；2插座方案能否容纳Box取决于实际插头和经批准的布线方案，A$30线材预留不等于已解决适配。

可选蜂窝硬件：[RUT241065000](https://www.scorptec.com.au/product/networking/modems-and-routers/103651-rut241065000) A$275促销（常规319）、2年保修，单SIM、100Mbps WAN/LAN；不要为备援把千兆FTTP主路径无意降为100Mbps。[厂家故障切换文档](https://wiki.teltonika-networks.com/view/RUT241_Failover)说明能力，实际固件/套餐/路由配置未核实；无配置变更。厂家12V测试约1.06W空闲、1.31W LTE、3.28W高负载，[原始功耗页](https://wiki.teltonika-networks.com/view/RUT241_Power_Consumption)属于DC测试；成本模型用含适配器4W假设，不称为墙上测量。

| 网络路径 | 费用/准入 | 结论 |
|---|---|---|
| 已有手机人工热点 | 若现有套餐允许且有余量，新增订阅可为0；实际套餐未读取 | 最低成本人工应急候选，不等于无人值守故障切换 |
| ALDImobile 60GB/365日 | 当前A$125；[2026-09-30 CIS](https://m3.aldimobile.com.au/docs/critical_information_summary_-_aldimobile_365_day_data_plans.pdf)明确排除商业、M2M和IoT/自动监测设备 | **排除为自动ClimateOS Box备援套餐**，不能因为便宜而采用 |
| Connect by Process Link 1GB/月IoT | [公开资费](https://connectsims.com.au/plans) A$14.47/月含GST，即A$173.64/年；按月、无设置费，需要有效ABN；超量费用另计 | 用于有条件成本情景；覆盖、运营商、APN、条款、资格和超量上限未准入。不开户、不订阅、不联系供应商 |

蜂窝仅建议承载小体量状态及已批准的固定快照，不传大模型、系统更新或无上限重试。未来先测TLS/重试等实际流量并设置限额；1GB不是已证明足够。[服务条款](https://connectsims.com.au/service-terms)还列有一次SIM费，具体金额未取得，暂计入A$30附件/SIM预留，可能不足；不保证特定设备或地点可用。仅出站管理、禁止公网暴露管理端口，复用既有身份/MFA及最小权限；不增加付费远程管理平台。FTTP和蜂窝可能同时受停电、基站/回传故障影响，独立性尚未验证。

## ClimateOS Box 备选与完整BOM

Box最初仅是**只读镜像、缓存、监测与本地检查点**。现有云发布链保持不变，Box无发布凭据。所有候选需验证Linux支持、SSD健康/耐久、时钟、断电恢复、USB UPS以及实际负载；不借用DORA或Council设备。

| 路径 | 本轮公开价格/配置依据 | 功率情景：空闲–较忙，平均假设 | 权衡和准入缺口 |
|---|---|---|---|
| 自有闲置设备优先 | 节点A$0是假设，不证明存在合适库存；设备所有权/健康待确认 | 10–35W，均值20W | 最低资本支出；旧SSD、风扇、闲置电耗及LTS兼容未知 |
| 翻新M720q x86 | [MaxDirect](https://maxdirect.com.au/products/lenovo-thinkcentre-m720q-tiny-i5-8400t-8gb-refurbished)当前选项i5-8400T、16GB/256GB，A$279、12月保修、售罄；URL中的8GB不是当前选项 | 6–25W，均值12W | 可维修、x86兼容；历史磨损/SSD TBW未知，非现场防尘防水设备 |
| 无风扇Shuttle DL30N N100 | [Scorptec](https://www.scorptec.com.au/product/branded-systems/nuc-mini-pc/109002-dl30n-n100)裸机A$559、3年；RAM预留60+SSD70，节点合计689 | 5–20W，均值10W | [厂家](https://global.shuttle.com/products/productsSpec?pn=DL30N+SERIES)双2.5Gb LAN、DDR5至16GB、M.2/2.5、Ubuntu支持、0–40°C；65W适配器不是实际功耗。无风扇不等于可暴露于户外 |
| Raspberry Pi5 4GB + SSD | [Core starter kit](https://core-electronics.com.au/raspberry-pi-5-4gb-starter-bundle.html) A$284，含电源/散热/卡；[256GB SSD+HAT](https://littlebirdelectronics.com.au/products/raspberry-pi-ssd-kit-256gb-with-m2-5-hat) A$169售罄；兼容外壳预留35，合计488 | 4–15W，均值7W | [厂家](https://www.raspberrypi.com/products/raspberry-pi-5/)建议足够电源和主动散热；ARM依赖、HAT/外壳配合、SSD TBW和套件保修需复核。持续写入优先SSD，不把microSD当唯一恢复副本 |

功率区间与均值全部为敏感性假设，不是厂家实测、TDP推导或本地测量。x86未来优先适配现有受支持Linux LTS；[Ubuntu生命周期](https://ubuntu.com/about/release-cycle)需连同目标硬件驱动复核。Pi采用受支持系统及ARM构建，不假定所有x86工具可迁移。SSD选型门槛：公开TBW/保修、健康计数、预计日写入量×年限×写放大余量；当前候选均未完成该准入。消费级SSD不得默认有断电保护。AC恢复、软件/硬件watchdog、温度和24/7运行条件全部留给后续验收，不修改任何现有系统。

共享情景BOM：网络UPS119 + 线材预留30 + 独立备份介质预留120 = **A$269**。线材、RAM、SSD、外壳和备份介质的预留不是已选SKU报价，不能据此采购。两类UPS电池费用暂用预算预留：网络80、GPU180，在第3年计一次；更换资格、原厂电池价格及人工待确认。若网络UPS的服务成本超过整机，应比较合规整机更换，不能默认自行换电池。

## 可复算能耗与3/5年TCO

输入见[cost_assumptions.json](cost_assumptions.json)，程序[compute_costs.py](compute_costs.py)，实际输出[JSON](evidence/cost_results.json)/[CSV](evidence/cost_results.csv)。公式：

`电网平均W = (节点墙上W + NTD/路由器20W) / 0.90 + UPS固定3W`

`年kWh = 电网W × 8760 / 1000`；`TCO = 节点及共享BOM + 年数×年电费 + 到期电池预留`。

此处效率90%表示负载相关损耗，3W单列固定损耗，均未经测量；若未来使用包含待机损耗的总效率，不应再加3W。电价A$0.35/kWh是假设，不是用户账单。3年末包含一次电池预留，5年同样一次；热环境若2年换一次，5年另加A$80。

| 情景（含网络、UPS、备份预留） | 首期A$ | 年kWh | 年电费A$ | 3年A$ | 5年A$ | 5年敏感性A$ |
|---|---:|---:|---:|---:|---:|---:|
| 复用 | 269 | 415.61 | 145.46 | 785.39 | 1076.32 | 601–2071 |
| 翻新x86 | 548 | 337.75 | 118.21 | 982.63 | 1219.06 | 834–2118 |
| 无风扇x86 | 958 | 318.28 | 111.40 | 1372.19 | 1594.99 | 1233–2412 |
| Pi+SSD | 757 | 289.08 | 101.18 | 1140.53 | 1342.89 | 1020–2095 |

敏感性同时采用节点上述区间、网络10–35W、UPS效率85–95%、固定2–5W及电价0.25–0.45；这是情景范围，不是置信区间。没有计入原有固定宽带费用、配送/人工、涨价、故障损失或非计划整机替换；它是增量决策TCO而非全组织账单。

- **可选蜂窝增量**：路由器275+附件预留30，电力4W经UPS损耗约13.63/年，IoT计划173.64/年；3年约 **A$866.80**，5年 **A$1241.33**。不含超量、配送或替换故障。套餐资格未通过，金额仅比较，不构成承诺。
- **可选GPU UPS自身增量**：459 + 第3年电池预留180 + 假设8W待机损耗24.53/年，3年 **712.58**、5年 **761.64**；不含GPU耗电及随GPU负载变化的转换损耗，因此不是完整GPU TCO。
- **GPU按需算例**：每天4h×350W，另20h由80W空闲改成3W关机，并加12W常开Box，理论减少456.98kWh/年，即 **A$159.94/年**；未计不同UPS损耗。350/80/3W及4h均是假设，既不证明GPU01功耗，也不证明任务性能等价。

结论：现阶段先确认闲置设备和实际墙上功耗，优先把持续服务与GPU计算分开；仅凭较低名义功率不足以证明新买Pi或无风扇节点更便宜。所有采购、配置、系统迁移保持HOLD。
