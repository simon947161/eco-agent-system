# Source register and evidence quality

Access date for all public hardware/network pages below: **2026-12-09 Australia/Sydney** (2026-12-08 UTC). Prices are AUD page observations, not historical quotes, cart totals or offers accepted. No accounts, contact forms, subscriptions or purchases were used. Public web access was for research, not new environmental acquisition. Sources can change after this fixed report.

## Primary technical and service evidence

| ID | Source | Admitted finding | Limitation |
|---|---|---|---|
| S01 | [Microsoft Event41](https://learn.microsoft.com/en-us/troubleshoot/windows-client/performance/event-id-41-restart) | Unexpected shutdown event alone cannot identify cause | Diagnostic explanation, no GPU01 records |
| S02 | [Microsoft reboot events](https://learn.microsoft.com/en-us/troubleshoot/windows-server/performance/troubleshoot-unexpected-reboots-system-event-logs) | Provider-qualified shutdown/boot/crash chronology | Windows/server examples require actual target interpretation |
| S03 | [CyberPower CP1600 AU](https://www.cyberpower.com/au/en/product/sku/cp1600epfclcd) | Rated load, sine/PFC/AVR, AU outlets, HID, battery, warranty and 9.7/2.6min runtime points | Full graph not extracted; linked data-sheet endpoint inaccessible; no actual load testing |
| S04 | [CyberPower CP900 AU](https://www.cyberpower.com/au/en/product/sku/cp900epfclcda) | Rated load, compatibility, runtime anchors and service features | Battery revision discrepancy with S05 remains open |
| S05 | [Manufacturer AU brochure hosted by Wagner](https://www.wagneronline.com.au/attachments/CyberPower/CP900EPFCLCDa_CP1500EPFCLCDa.pdf) | 2023 AU CP900: three battery/three surge outlets; RBP0051 | Older document, not proof of the unit to be purchased |
| S06 | [Eaton 5E900UIAU](https://www.eaton.com/au/en-gb/skuPage.5E900UIAU.html) | 900VA/480W, AU outlets, USB, AVR, RCM and battery specification | Active-PFC/waveform compatibility not established here |
| S07 | [Eaton runtime tool](https://eg.eaton.com/ups-battery-runtime/en-au/5E900UIAU) | Official curve source exists | Numeric curve at relevant network load unavailable; no fabricated runtime |
| S08 | [ACMA RCM labelling](https://www.acma.gov.au/step-5-label-your-product) | RCM/supplier labelling context | No independent product compliance audit or legal conclusion |
| S09 | [NBN blackout guidance](https://www.nbnco.com.au/learn/what-happens-in-a-power-blackout) | Technology/power conditions limit service; customer equipment needs power | Target's installed FTTP battery/configuration and upstream continuity unknown |
| S10 | [RUT241 failover](https://wiki.teltonika-networks.com/view/RUT241_Failover) | WAN backup capability | Firmware, target topology and existing router support untested |
| S11 | [RUT241 power tests](https://wiki.teltonika-networks.com/view/RUT241_Power_Consumption) | Manufacturer DC test conditions/readings | Not AC wall power; model assumes 4W including adapter |
| S12 | [ALDI current data plans](https://www.aldimobile.com.au/collections/data-plans) and [CIS](https://m3.aldimobile.com.au/docs/critical_information_summary_-_aldimobile_365_day_data_plans.pdf) | A$125/60GB/365d; September2026 CIS excludes IoT/M2M/automated monitoring | Excluded as automatic Box backup plan, no signup |
| S13 | [Connect plans](https://connectsims.com.au/plans) | 1GB A$14.47/month including GST; business ABN and excess fees | Eligibility/coverage not admitted; price page includes ex/inc GST values |
| S14 | [Connect service terms](https://connectsims.com.au/service-terms) | Organization ABN required; SIM one-off fee; device/coverage not guaranteed; monthly billing and cancellation terms | SIM amount not quoted; A$30 accessories/SIM planning allowance may be insufficient; no contract acceptance |
| S15 | [Shuttle DL30N specification](https://global.shuttle.com/products/productsSpec?pn=DL30N+SERIES) | Interfaces, memory/storage, Linux, temperature and adapter rating | No target workload test or field qualification |
| S16 | [Raspberry Pi5](https://www.raspberrypi.com/products/raspberry-pi-5/) | System, power/cooling and PCIe/HAT requirements | Complete assembled SKU, warranty, SSD endurance and case compatibility unresolved |
| S17 | [Ubuntu release cycle](https://ubuntu.com/about/release-cycle) | Supported LTS lifecycle reference | Does not certify proposed device drivers or existing applications |
| S18 | [SQLite atomic commit](https://www.sqlite.org/atomiccommit.html) | Transaction recovery mechanism and storage assumptions | Electrical power failure not reproduced |
| S19 | [SQLite backup API](https://www.sqlite.org/backup.html) | Consistent database backup mechanism | Test backup stayed on same disk, not independent failure domain |

## Dated retailer observations used in BOM

| ID | Item and observed AUD value | Source | Availability/warranty caveat |
|---|---|---|---|
| P01 | CP1600EPFCLCD 459 | [Umart](https://www.umart.com.au/product/cyberpower-systems-pfc-sinewave-series-1600va-1000w-tower-ups-cp1600epfclcd-78324) | Page showed stock notification; regional availability not secured; manufacturer 2y |
| P02 | CP900EPFCLCDa 299 | [Umart](https://www.umart.com.au/product/cyberpower-pfc-sinewave-series-900va-540w-10a-tower-ups-with-lcd-and-6-au-outlets-cp900epfclcda-59565) | Availability subject to store; manufacturer 2y |
| P03 | Eaton5E900UIAU 119 sale /129 regular | [Scorptec](https://www.scorptec.com.au/product/ups/ups/104877-5e900uiau) | Promotion shown until03Jan; listed2y; no order |
| P04 | RUT241065000 275 sale /319 regular | [Scorptec](https://www.scorptec.com.au/product/networking/modems-and-routers/103651-rut241065000) | Promotion until03Jan; delivery in stock at read;2y; no postage estimate requested |
| P05 | M720q i5-8400T 16GB/256GB 279 | [MaxDirect](https://maxdirect.com.au/products/lenovo-thinkcentre-m720q-tiny-i5-8400t-8gb-refurbished) | Sold out;12months; live selected configuration differs from URL slug |
| P06 | Shuttle DL30N N100 barebone559 | [Scorptec](https://www.scorptec.com.au/product/branded-systems/nuc-mini-pc/109002-dl30n-n100) | 3y; RAM/SSD not included in quoted barebone |
| P07 | Pi5 4GB starter kit284 | [Core Electronics](https://core-electronics.com.au/raspberry-pi-5-4gb-starter-bundle.html) | Listed in stock, includes GST; kit/HAT combination warranty not established |
| P08 | Pi256GB SSD + M.2 HAT169 | [Little Bird](https://littlebirdelectronics.com.au/products/raspberry-pi-ssd-kit-256gb-with-m2-5-hat) | Out of stock / leadtime listing; not immediately deliverable |

P01–P08 are listed product values. All unspecified parts and battery replacement amounts in the model are explicitly **allowances**, not sourced SKU quotes. Existing electricity tariff, device inventory and power readings were not accessed. No price assertion is based solely on a search-engine snippet where the live page was available; the older A$95 ALDI tariff was discarded after reading the current CIS.

## Fixed software/governance evidence

The [README baseline table](README.md) supplies full PR217/218/220 HEADs and review links. The [dependency inventory](RECOVERY_ARCHITECTURE.md) links exact main blobs for local continuity, Mission Control and KITTY. These existing architecture documents establish patterns and code scope, not proof that a particular runtime is currently active on GPU01.

Site v7 source identifier `723d24bb6cd224c8ca87745d8eac3ccf51bbefab`; archive metadata SHA256 `0512a7b7b0641455e37e8d1bdfe16f7f31a3eb39b8fe887e616852ff18b4949a`, 634880 bytes, 21 files: carried from PR218. **Archive bytes were not retrieved or verified.** These metadata do not close the live-source/restore gate.

The public source notes contain no private event bodies, serials, credentials, local addresses or Council records. The actual evidence JSONs describe this run's host boundary, temporary model, arithmetic and package verification; they are separate from public-source product claims and future proposals.
