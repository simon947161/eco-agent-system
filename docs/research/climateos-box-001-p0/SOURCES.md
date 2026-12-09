# 来源与访问证据

访问日统一为2026-12-09 AEDT。以下为本轮实际返回的页面/索引的简短观察；不是供应商合格审计。未下载或再分发第三方完整材料、图纸、图片或环境数据。页面公开不等于内容开源；保留链接和必要短摘要。原始网页全文不进入GitHub。

|ID / 来源|版本或时点|本轮观察|权利/访问限制|
|---|---|---|---|
|[S01 RBA daily FX](https://www.rba.gov.au/statistics/frequency/exchange-rates.html)|2026-12-09|1 AUD = 0.6593 USD = 4.4006 CNY; research conversion only.|public official table; no commercial-rate guarantee|
|[S02 DFRobot SEN0604](https://www.dfrobot.com/product-2830.html)|unversioned; read 2026-12-09|USD69 single/65 at10+; moisture ±2/3 percentage-point bands, temperature ±0.5C; EC ±3/5% FS; 0.5W@24V; 5–30V; RS485. Accuracy not independently verified.|manufacturer copyright; link and short paraphrase only; footer $0 widget ignored|
|[S03 SenseCAP S2105](https://www.seeedstudio.com/SenseCAP-S2105-LoRaWAN-Soil-Temperature-Moisture-and-EC-Sensor-p-5358.html)|unversioned|LoRaWAN Class A AU915 option; soil VWC ±3/5 percentage-point bands; EC ±5/10%; IP66 and replaceable non-rechargeable battery; gateway separate.|manufacturer copyright; price absent in parsed current page|
|[S04 METER TEROS12](https://metergroup.com/products/teros-12/)|unversioned current product|Generic VWC ±0.03 m3/m3; medium-specific ±0.01–0.02; SDI12/DDI; current temperature ±0.5C at0–60C. Reference candidate, no price confirmed.|manufacturer copyright; not a metrological certificate|
|[S05 Seeed Wio-E5 module](https://www.seeedstudio.com/LoRa-E5-Wireless-Module-p-4745.html)|unversioned|STM32WLE5JC integrated MCU/radio module candidate. Exact AU firmware/security/price need validation.|manufacturer copyright; engineering price assumption only|
|[S06 Espressif ESP32-C3](https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf)|v2.2 returned|Chip deep-sleep 5uA; secure boot/flash encryption capability; board power is not chip power.|manufacturer datasheet; no firmware copied|
|[S07 TI BQ25185](https://www.ti.com/product/BQ25185)|RevB 2026-08-25|Single-cell linear solar-input/power-path charger supporting LiFePO4 and thermal monitoring. Candidate, not validated circuit.|manufacturer copyright; 4W energy scenario not a reference design|
|[S08 Ecowitt WH51](https://shop.ecowitt.com/products/wh51)|unversioned live product|USD17.99 displayed one pack/CN/NA915 selection; Oceania433 option; gateway separate; free app/server described; not absolute root-zone reference.|manufacturer copyright; variant/shipping/tax differ|
|[S09 Davis EnviroMonitor](https://www.davisinstruments.com/pages/enviromonitor)|unversioned|Cellular gateway USD1095; IP gateway USD495 displayed; annual service/activation extra; nodes/sensors separate.|manufacturer copyright; bundled examples and old service table conflict with S10|
|[S10 Davis annual plans](https://www.davisinstruments.com/pages/annual-service-plans-1)|unversioned|Published cellular RegionA USD240–432/year, RegionB288–480; IP120–216. Country availability unconfirmed; authoritative dedicated page preferred over S09 examples.|manufacturer copyright; not an Australian quote|
|[S11 FAO56 chapter2](https://www.fao.org/4/x0490e/x0490e06.htm)|FAO56 1998|Daily Penman-Monteith reference ET and required meteorological basis.|public reference; equations implemented independently, no document redistribution|
|[S12 FAO56 chapter8](https://www.fao.org/4/x0490e/x0490e0e.htm)|FAO56 1998|TAW/RAW, stress-adjusted ET and root-zone balance; effective rainfall and management required.|public reference; synthetic simplification explicitly bounded|
|[S13 SHT45](https://sensirion.com/products/catalog/SHT45)|unversioned|Typical ±1%RH/±0.1C chip specs, factory calibration; installed shield/exposure error additional.|manufacturer copyright; no assembled outdoor accuracy claim|
|[S14 JLCPCB PCBA fees](https://jlcpcb.com/help/article/pcb-assembly-price)|updated 2026-09-09|Economic setup USD8.18/stencil1.53 and joint/feeder fees listed; not total board cost.|manufacturer copyright; FAQ differs, exact BOM not uploaded|
|[S15 Seeed Fusion lead time](https://support.seeed.cc/portal/en/kb/articles/how-long-do-fusion-pcb-pcba-orders-take)|unversioned|Indicative PCBA ~7 business days OPL/~20 non-OPL; shipping and design issues extra.|manufacturer copyright; not committed lead time|
|[S16 PCBWay assembly capabilities](https://www.pcbway.com/assembly-capabilities.html)|unversioned|Minimum as low as5; AOI/Xray/ICT/customer functional test offered; yield marketing not accepted as BOX yield.|manufacturer copyright; quotation/lot traceability not verified|
|[S17 ACMA supplier pathway](https://www.acma.gov.au/5-steps-suppliers)|current read|Rules, compliance evidence, records, responsible-supplier registration, labelling pathway.|official public guidance; applicability not certified|
|[S18 LIPD2025](https://www.legislation.gov.au/F2025L01047/asmade/2025-09-05/text/original/epub/OEBPS/document_1/document_1.html)|F2025L01047; commenced 2025-10-01|Table8 digital modulation915–928MHz1W EIRP subject clause43 peakPSD≤25mW/3kHz; frequency hopping has different conditions. Product assessment pending.|official legal source; short reference only; no operating authorization inferred|
|[S19 EESS scope](https://www.eess.gov.au/Equipment/)|current read|Extra-low-voltage equipment differs from in-scope mains equipment; AC adaptor and overall safety need separate classification.|official guidance; no safety exemption asserted|
|[S20 IATA battery guidance](https://www.iata.org/contentassets/05e6d8742b0047259bf3a700bc9d42b9/lithium-battery-guidance-document.pdf)|2026|Lithium battery transport classification/testing summaries including UN38.3; final packing/mode/carrier requirements pending.|copyright guidance; no document copied; final pack unselected|
|[S21 OAIC APP concepts](https://www.oaic.gov.au/privacy/australian-privacy-principles/australian-privacy-principles-guidelines/chapter-b-key-concepts)|current read|APP entity scope and exceptions require assessment; location/account data privacy by design.|official guidance; no blanket small-business exemption assumed|
|[S22 ATO GST](https://www.ato.gov.au/businesses-and-organisations/gst-excise-and-indirect-taxes/gst/how-gst-works)|updated 2026-09-14|10% GST generally; eligible input credits distinguish cash flow and cost.|official guidance; scenario tax status not tax advice|
|[S23 EU RED](https://single-market-economy.ec.europa.eu/sectors/electrical-and-electronic-engineering-industries-eei/radio-equipment-directive-red_en)|current read|Radio conformity/export assessment; cybersecurity/CRA transition requires current review at release.|official guidance; no EU conformity claim|
|[S24 IPAustralia ATMS](https://search.ipaustralia.gov.au/trademarks/search)|current read|Public search interface exposed unresolved result template/error; no reliable returned mark result set.|official search; brand NOT_CLEARED; no absence claim|
|[S25 US11674944B2](https://patents.google.com/patent/US11674944B2/en)|publication identifier fixed|In-ground wireless soil-moisture sensing with integrated power/solar embodiments; potential overlap to review.|public patent publication; claims/family/legal status not cleared|
|[S26 US7216659B2](https://patents.google.com/patent/US7216659B2/en)|publication identifier fixed|Low-power wireless environmental monitoring/irrigation family; broad prior-art warning.|public patent publication; Google status not official FTO|
|[S27 US20160157446A1](https://patents.google.com/patent/US20160157446A1/en)|publication identifier fixed|CropX topographic/soil-zone irrigation interface and sensor extrapolation; relevant spatial-claims caution.|public patent publication; abandoned label does not clear related rights|
|[S28 DFRobot SEN0575](https://wiki.dfrobot.com/sen0575/)|unversioned|Rain gauge resolution0.28mm; resolution is not accuracy; flow calibration/exposure pending.|manufacturer copyright; short specification only|
|[S29 Apogee SP110 manual](https://www.apogeeinstruments.com/content/SP-110-manual.pdf)|returned current manual|Calibration uncertainty<3% at1000W/m2; drift<2%/year; classC; silicon spectral response matters.|manufacturer copyright; genericFAQ5% differs, exact model/version must be fixed|
|[S30 IRROMETER200SS](https://irrometer.com/pdf/403.pdf)|returned current sheet|Watermark matric tension candidate; sheet0–239kPa vs catalog0–200; interface/readout range must be fixed.|manufacturer copyright; no numerical accuracy verified|
|[S31 Davis6410](https://www.davisinstruments.com/collections/weather/products/anemometer-for-vantage-pro2-vantage-pro)|unversioned|USD216 sale/240 list; no full operational accuracy extracted; wind-tunnel upper limit not accuracy.|manufacturer copyright; sensor and siting validation pending|
|[S32 Seeed customization](https://www.seeed.cc/customization)|unversioned|Light customization through end-to-end design/manufacturing offered; product-specific MOQ/NRE unconfirmed.|manufacturer copyright; no contact or submission|
|[S33 Quectel BG95](https://www.quectel.com/product/lpwa-bg95-cat-m1-cat-nb2-egprs-series/)|unversioned|LTE-M/NB-IoT family candidate; exact AU bands/operator approval/PSM/subscription unresolved.|manufacturer copyright; no coverage or tariff claim|
|[S34 SenseCAP campaign price](https://www.seeedstudio.com/sensecap-anniversary-week.html)|campaign age not confirmed|Search index returns S2105 USD179; historical/indicative only, not confirmed current purchasable price.|manufacturer copyright; not used as procurement quote|
|[S35 FCC access attempt](https://www.fcc.gov/engineering-technology/laboratory-division/general/equipment-authorization)|2026-12-09 attempt|Tool could not access page; US authorization details remain access gap.|NOT_RETRIEVED; no substantive claim based on page|
|[S36 IPAustralia classes](https://tmgns.search.ipaustralia.gov.au/)|current read|45-class classification search; candidate9/42/44 need professional scope and similarity review.|official search; classes here preliminary analyst mapping|
|[S37 JLCPCB FAQ discrepancy](https://jlcpcb.com/help/article/pcb-assembly-faqs)|updated2026-09-09|FAQ displays setup8/stencil1.50 unlike detailed price page; price uncertainty recorded.|manufacturer copyright; no copied table|
|[S38 Seeed ODM leadtime](https://www.seeed.cc/post/unveiling-seeed-studios-odm-offerings-tailored-solutions-for-your-needs)|historical public article|Light customization advertised2–8weeks; not hardware engineering/field validation duration.|manufacturer copyright; commitment absent|

研究检索保留为主题级轨迹：土壤传感器公开规格/价格；JLCPCB/Seeed/PCBWay制造与MOQ；ESP32/STM32WL/充电/蜂窝；FAO56；ACMA/EESS/IATA/OAIC/ATO/RED；Google Patents上述三篇文献；ClimateOS/EcoEngine商标相关词及ATMS。S24未取得可核查商标结果集，S35访问失败，S34仅索引价格，均不得据此断言权利清晰、FCC合规或当前可购买。

冲突处理：优先具体型号当前官方规格，不拼接不同年代经销数据；JLC费用/FAQ、Davis年费/主页、Apogee具体手册/泛化FAQ、Watermark表/目录均保留差异。需要实际报价、注册资料或完整型号时保留UNKNOWN，不用搜索摘要补齐。

## 商标补充检索

|ID/来源|本轮观察|限制|
|---|---|---|
|[S39 CIPO CLIMATEOS](https://ised-isde.canada.ca/cipo/trademark-search/2150902)|官方索引显示ClimateView AB、第42类、申请2150902/国际1629419/注册TMA1259329及2024-09-30注册日|详情直连失败；现行状态及AU/CN范围未清；不是法律意见|
|[S40 CIPO公报2024-07-10](https://www.ic.gc.ca/opic-cipo/tmj/eng/10Jul2024_en.pdf?edition=07-10&year=2024)|官方公报索引第1083页出现同名/同一申请|PDF直连失败；与S39同一证据家族；未复制完整公报|

查询词为 `"ClimateOS" trademark`、`"EcoEngine" trademark Australia`。同名线索升级品牌风险，不推断澳洲侵权；没有EcoEngine有效结果不代表可用。机器登记共40项，含上述访问缺口。
