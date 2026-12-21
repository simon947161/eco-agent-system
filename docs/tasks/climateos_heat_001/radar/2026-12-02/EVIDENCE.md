# Evidence ledger · 证据台账 · HEAT-204.2026-12-16.1

Checked 2026-12-16 UTC. 仅核列明的公开文本，VERIFIED 限于所述来源确实报告该项，未复制论文图表或独立验证研究。UNKNOWN 适用于未注明的置信区间、许可、同行评审细节与迁移能力。仅链接和概述。原始说法见 [12 月 2 日指令](ISSUE_204.txt)，不因转录而采信。

## Findings by slide / 按页核查

**N · 4 · UNVERIFIED primary.** [Han et al., Using high-frequency data to quantify how urban nature affects air temperature and energy consumption](https://doi.org/10.1073/pnas.2619288123). Publisher returned cookieAbsent. [Secondary abstract](https://www.lifescience.net/publications/2283565/using-high-frequency-data-to-quantify-how-urban-na/) corroborates the proposed PNAS dates (online Nov 2, issue Nov 10, 2026), spatial vegetation/water/building data plus daily temperature and electricity, Shenzhen 2021. 待原文验证的二手数值为降温最多 1.27°C、升温 0.29°C、约 20°C 附近降温最强、年净节电估计 15 亿 kWh。约 20°C 并非用电响应阈值。模型设定、误差、归因、评审和许可待核。不可移植至 Cooma、Tumut 或高山。Test winter heating penalties and heatwave performance separately.

**G · 5 · VERIFIED record/abstract.** [Lund](https://portal.research.lu.se/en/publications/synergistic-integration-of-waste-heat-and-ground-source-heat-pump/) · [DOI](https://doi.org/10.1016/j.rser.2026.116917). Jodeiri, Romanov & Lygnerud, *Synergistic integration of waste heat and ground-source heat pumps in district heating systems*, RSER 235, 116917, July 2026. Peer-reviewed review, CC BY per record. 集中与分散配置、储热、控制和地下长期热平衡有摘要依据。No transferable COP or saving. Missing local load curves and long-term ground response could reverse any benefit.

**R · 6 · VERIFIED record/abstract.** [Aalborg](https://vbn.aau.dk/en/publications/review-of-tools-and-methods-to-identify-excess-heat-potentials-in/) · [DOI](https://doi.org/10.1016/j.rser.2026.117000). Sorknæs, Nielsen, Johannsen, Yuan & Christensen, *Review of tools and methods to identify excess heat potentials in district heating*, RSER 236, 117000, Aug 2026. Peer-reviewed, CC BY 4.0 per record. Methods classification, 253 publications spanning 1988–2025, not 253 working installations. 空间、温度、时序三道筛选为本稿建议，不宣称综述测出可利用比例。Selection and site heterogeneity limit extrapolation.

**V1 / V2 · 7 · UNVERIFIED versions.** Robert Fraley, candidate *Anthropogenic Waste Heat as a Growing and Under-accounted Climate Forcing* ([archive](https://essopenarchive.org/doi/10.22541/essoar.15002155), [v1](https://doi.org/10.22541/essoar.15002155/v1), [v2](https://doi.org/10.22541/essoar.15002155/v2)). Archive search metadata only. Candidate preprint dates Apr 17 and Jul 30, 2026, versions, coefficients, years, denominator definition and changes UNKNOWN. 无可核全文，不推断同行评审。**CONTRADICTED as exact arithmetic**: 18.4/46 = 0.400. A rounded or different denominator could differ. Neither 39% nor 40% establishes a warming contribution.

**E · 8–9 · VERIFIED.** [Forster et al., Indicators of Global Climate Change 2025](https://essd.copernicus.org/articles/18/3889/2026/), ESSD 18, 3889, 11 Jun 2026, peer-reviewed data description, CC BY 4.0. EEI section, Fig. 7b discussion: 1976–1995 0.40 [−0.03, 0.84], 2006–2025 1.04 [0.82, 1.25] W/m². 2021–25 uses ocean heat change scaled assuming 91% ocean share. 保留原区间，不以中心值代替不确定性。

**H · 8 · VERIFIED.** [von Schuckmann et al., Heat stored in the Earth system 1960–2020: where does the energy go?](https://essd.copernicus.org/articles/15/1675/2023/), ESSD 15, 1675, 17 Apr 2023, peer-reviewed data description, CC BY 4.0. Heat inventory abstract, 1971–2020 accumulation 381 ± 61 ZJ, approximately ocean/land/cryosphere/atmosphere 89/6/4/1%. EEI 2006–20 0.76 ± 0.2 W/m². 与 E 后窗共享 15 年，估算版本不同，不能拼成三个独立点或用差值推算五年趋势。

**W · 8 · VERIFIED wording, exact split CONTRADICTED.** [WMO, Earth’s climate swings increasingly out of balance](https://wmo.int/media/press-release/earths-climate-swings-increasingly-out-of-balance), 23 Mar 2026 press release, not a peer-reviewed inventory. Reports **more than** 91% ocean, approximately 5% land, 3% ice, 1% air. 该段未给精确统一时间窗和误差。不能强制加总、替换 H 或将 1% 当任意年份的常数。

**F · 3, 10–11 · VERIFIED abstract.** [M. G. Flanner, Integrating anthropogenic heat flux with global climate models](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2008GL036465), GRL, 16 Jan 2009. Spatial inventories and equilibrium climate experiments distinguish concentrated regional heat from global averages. A future scenario cannot validate current local exposure. 该文 AHF 强迫项不等同于温室气体的辐射强迫，亦不能校准本页假设功率。

**T · 14 · VERIFIED transcription only.** [#236 fixed comparison](https://github.com/simon947161/eco-agent-system/blob/3e0f4022aa6961c773346f8c32d2b4b19bdbdf54/docs/tasks/climateos_heat_001/terminal_cooling_p0/COMPARISON_ZH.md), 2026-12-16 supplement. Hot 15–16 and cool 06–07 are separate synthetic hours, no observation date. At 40/24°C dry/wet bulb, 1 kWh IT + 0.060 common pump + 0.180/0.080 terminal = 1.240/1.140 kWh. Assumed inlet 45/32°C vs 46°C limit, no concurrent building load. Dry rejection 1.240 kWh thermal sensible. Tower 0.969 latent + 0.171 sensible, 1.425 L evaporation + 0.475 L blowdown = 1.900 L makeup. Dry zero excludes maintenance. 凉时两组均供暖 0.600 kWh 热量，假设接入余热后总电量分别 1.293/1.273 kWh，补水 0/1.089 L。两时段不得年化。需核最小供液裕量、持续任务、湿球、水源、水质与受体，不作选型建议。

## P · 1–3, 9–16 · synthetic assumptions / 防止重复计算

- Fix the service, interval and control volume. Count imported fuel or electricity once. Do not sum generation input, grid losses already embedded in it and final use. Separate on-site generation, exports and onsite storage. Allocate shared plant loads once across industry, transport and buildings.
- 太阳能等截获的既有能流、燃料释放的储能、从冷库搬运的热量须分开。冷凝排热包含冷量和压缩机功，回收是内部转移，不能将截获量再记为外部节能。显热与潜热各记一次，储量变化与跨边界通量核对。
- 全球口径下 1 W/m² × 5.101×10¹⁴ m² = 510.1 TW。假设 18.4 TW 对应 0.03607 W/m²。1.04 W/m² 对应 530.504 TW。二者比 3.4684% 只是尺度比较。按 1% 假设得到 5.30504 TW，不能据此重构 46 TW。EEI is net planetary uptake, not an independent input to add to direct heat or greenhouse forcing.
- 冷库 100 kW ÷ 3 得电功率 33.333… kW，排热 133.333… kW，截获 60% 为 80 kW，剩余 53.333… kW。功率乘小时才是 kWh。全部为教学算术。No forecast, no site calibration, no emission credits.
