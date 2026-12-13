# Independent-product replication: NOAA PSL GPCP V2.3

GPCP V2.3 monthly satellite-gauge precipitation (mm/day), NOAA PSL THREDDS/NCSS. Same pre-specified rectangles and same 1991–2020 calendar-month local p20, -6…+6 month search. The archived GPCP V2.3 series ends March 2024, so the common test period is 1981-01–2024-03 (519 months). Each rectangle has six 2.5° grid cells. Values are cosine-latitude area weighted, converted from mean mm/day to monthly accumulation. Twelve fixed-point CSV responses are retained in `gpcp_raw/`; source paths and SHA-256 entries are in `gpcp_reproduction_results.json`.

Results: lag 0 RR 1.1353 (n=519, A dry=100, B dry=96, joint=21); lag +2 RR 1.3464, RD 0.0643, unadjusted year-block RR CI [1.017014, 1.636905]. The interval is descriptive and not adjusted across 13 lags. Family max-|log(RR)| test p=0.8605 over 42 whole-year circular shifts. No cross-lag association is confirmed.

Comparison on the common 519-month period and sensitivities are in `cross_product_sensitivity.json`: equal-cell versus cos(latitude) weighting; linear detrend before calendar-month thresholds. These checks do not change the pre-specified primary analysis. Neither dataset tests causality; GPCP’s monthly satellite-gauge merged estimates are not station observations.

## Licence and attribution

ECMWF Climate Data Store’s product licence states the GPCP product may be used free of charge and requests copyright credit “copyright (year) GPCP”, acknowledgment, product version/resolution and the V2.3 dataset/literature citations. NOAA PSL also requests attribution to NOAA PSL, Boulder, USA. Exact sources: https://psl.noaa.gov/data/gridded/data.gpcp.html ; GPCP product licence https://object-store.os-api.cci2.ecmwf.int/cci2-prod-catalogue/licences/global-precipitation-climatology-project/global-precipitation-climatology-project_c10b2aa3e837855f9b1a9211a944c67fdb3a550acdb566cbb15da7a76867ffda.pdf ; dataset DOI https://doi.org/10.7289/V56971M6 . NASA POWER project use is free/no restriction with requested citation: https://registry.opendata.aws/nasa-power/ .
