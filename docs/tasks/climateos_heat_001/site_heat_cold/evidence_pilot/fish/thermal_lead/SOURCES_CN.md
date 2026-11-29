# 来源核查｜从原厂电表追到热回收和清洗边界

检索日期 2026-11-30。本记录限定“本次找到并核实的公开资料”。未公开的厂内记录，以及后续可能发布的数据，超出覆盖范围。下载并提交的新增内容仅为原作者以 CC BY 4.0 发布的两张文本表；其余报告通过原出处和章节定位。

## 检索路径及判定

| 路径 | 找到的记录 | 判定与出处 |
|---|---|---|
| 原始 DOI → 作者说明及公开清单 | v1，1 个说明、4 张数值表、1 张分项设备表图像、9 幅图。2021 年 1 月的唯一小时文件只列制冷与锅炉用电。 | 按文件名、字段、单位和原始行校验入账。作者说明把表 1 图片的扩展名写为小写，发布清单为 `06_Table_1.PNG`，对应同一项。[Zenodo v1 清单](https://zenodo.org/records/6563580) · [原始说明](../source/00_README_file.txt) |
| 原始 DOI → Widell 等 2022，§2.1–2.2、§3.4、结论及数据声明 | 油冷却器及去过热器取热，锅炉补足清洗温级，工厂另有多个用热端。作者说明厂内有多套采集系统；所分析的能源记录和月产量只占其中一部分。 | 可定位源侧和目标热水支路。数据声明回指同一 Zenodo 版本，“厂内有记录系统”不能证成两个测点有公开的共同时间轴。[论文全文](https://sintef.brage.unit.no/sintef-xmlui/bitstream/handle/11250/3029917/Widell2022efa_AAM.pdf?sequence=1) |
| 原论文 → 后续同厂研究，Svendsen 等、Bengsch 等 | 2023 年跟进工作沿用先前冷冻系统，分析冻结负荷、电力峰值、冷储能及其计算模型。 | 可关联原工厂的冷侧研究，公开内容未提供同期清洗取水及回收支路热量。数值模型输出没有纳入此次实测覆盖。[冷储能跟进研究 §2](https://ntnuopen.ntnu.no/ntnu-xmlui/bitstream/handle/11250/3133985/Svendsen_Bengsch_etal_2023.pdf?isAllowed=y&sequence=1) · [负荷曲线研究](https://www.sintef.no/en/publications/publication/0198cc71daa2-52b88ad7-6244-4e2c-aa63-6747cccfdf40/) |
| 原论文所引早期测量 → FHF 900915，TR A7487 §3.2–3.3 | Måløy 早期冷冻隧道、压缩机及油冷却回收资料。历史报告还记载两家加工企业曾共用制冷系统。 | 可作设备沿革线索；不同年份和共享回路均需识别，未从这些记录取得可配对的清洗热水事件。[FHF 项目与报告](https://www.fhf.no/prosjekter/prosjektbasen/900915/) |
| 厂名、地名和原料 → 运营方与地方许可 | 1993 年始建的 Måløy 食用鱼整冻与切片厂，官方识别号 SF-104。原研究报告记载同样的建厂年份和工艺，但原数据文件没有 SF-104 键。 | 同厂候选的身份线索，尚非跨数据表的传感器对应关系。[运营方](https://www.pelagia.com/facilities/pelagia-maloy) · [许可资料](https://www.norskeutslipp.no/WebHandlers/PDFDocumentHandler.ashx?aar=0&companyID=5463&documentID=212249&documentType=T&epslanguage=no) |
| Måløy 用水 → Nordic BAT 现场案例 §4.1.2、表 15；FHF 901367 | 前者报告全厂淡水/海水典型流量，以及 2014 年排水监测的年度汇总。后者研究送鱼至切片机的冷海水及原料温度。 | 两者均未给出有时间戳的清洗热水净取用；全厂进水、排水和冷海水循环分别保留。[用水与排放案例](https://www.diva-portal.org/smash/get/diva2%3A851619/FULLTEXT02.pdf) · [FHF 输送水项目](https://www.fhf.no/prosjekter/prosjektbasen/901367/) |
| 同城余热与热泵 → Måløy 鱼粉鱼油厂 | 当地另一厂有鱼粉干燥与蒸汽用热，供方描述 2025 年开始运行的热泵及热源温度变化。 | 厂区、工艺和研究窗口均不相同；即使热源温度有报道，也不能补入鱼片清洗需求。[另一厂的运营方资料](https://www.pelagia.com/facilities/pelagia-maloy-sildoljefabrikk) · [供方现场说明](https://www.enerin.no/news/blog-new-research-pilot-presented-at-hthp-symposium-2026) |
| #193 候选 → R717 清洗热泵数据 | 公开附件含 13.5 和 18 bar 条件下的 CIP 温度资料；对应项目为奥地利 Ennstal Milch 乳品厂。 | 不同工厂和服务边界。资料可用于识别测点需求，未用于估算挪威工厂。[数据包](https://zenodo.org/records/7627820) · [项目方的示范厂说明](https://enough-emissions.eu/demonstrator/hthp-dairy-austria/) |

检索采用原数据与论文 DOI、作者与 PCM-STORE 项目名开展前后向追索，并以 `Måløy / Trollebø / pelagic processing / hot water draw / oil cooler` 和 `varmegjenvinning / vaskevann / målinger / varmtvann` 等英挪词组交叉查找。原始数据归档和同厂论文优先于名称近似的工业案例。来源表保留最接近的候选及各自缺口，搜索结果数量未用作证据。

## 数值表、图像与许可

- `01_misc_data.txt` 和 `02_SEC_monthly_data.txt` 本轮新增，保留作者文本的原始字节、制表符、小数逗号及换行。发布方 MD5 依次为 `4b425b2d071f23ab5f37f2172d25899d` 和 `66cbb3ba07e895456d9147143e19af49`。表 01 的年度单位电耗有两个标为 2019 的记录，未自行改年。表 02 无日历字段，因此不能推定缺的是哪一个月。[分项原表](../source/01_misc_data.txt) · [月份原表](../source/02_SEC_monthly_data.txt)
- 图 1 是系统图，表 1 说明用电分项；图 2–3 为产量与构成，图 4–5 为用电分项、日总量与峰值，图 6–7 为单位产量能耗，图 8 为相对锅炉用电、产量及气温，图 9 为本次核对的两个逐时用电序列。未将图上像素转成水温或取用读数。[原论文图表](https://doi.org/10.18462/iir.gl2022.0034)
- 数据作者为 Eirik S. Svendsen、Kristina N. Widell、Håkon Selvnes、Alexis Sevault、Armin Hafner、Tom Ståle Nordtvedt（2022）。本次字段分类、覆盖统计与结论为派生分析。作者报告与其他运营方网页通过链接引用，未重新分发。[原始 DOI](https://doi.org/10.5281/zenodo.6563580) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
