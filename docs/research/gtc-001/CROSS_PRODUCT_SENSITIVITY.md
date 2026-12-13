# Cross-product and method sensitivities (same boxes, common period)

All comparisons use 1981-01–2024-03, 519 months; local calendar-month 1991–2020 p20; lag search -6…+6. Differences are descriptive, not alternate selected hypotheses.

|Product|weights|detrend before thresholds|lag0 RR|lag+2 RR|max-lag family p|shifts|
|---|---|---:|---:|---:|---:|---:|
|NASA POWER/MERRA-2|cosine|False|0.979|1.511|0.442|42|
|NASA POWER/MERRA-2|cosine|True|0.968|1.361|0.581|42|
|NASA POWER/MERRA-2|equal|False|0.969|1.545|0.419|42|
|NASA POWER/MERRA-2|equal|True|0.911|1.361|0.535|42|
|GPCP V2.3|cosine|False|1.135|1.346|0.860|42|
|GPCP V2.3|cosine|True|1.006|1.315|0.721|42|
|GPCP V2.3|equal|False|1.135|1.346|0.581|42|
|GPCP V2.3|equal|True|1.006|1.315|0.721|42|

Interpretation: at common-period PRIMARY cosine weighting with seasonal thresholds, NASA POWER/MERRA-2 lag+2 RR is about 1.511 (FWER p≈0.442); GPCP V2.3 is about 1.346 (p≈0.860). Equal weighting and simple linear detrending move point estimates but none produces a family-wise-confirmed signal. Seasonal stratification is built into the predeclared event threshold; circular whole-year shifts preserve month-of-year alignment and within-series order. Null resolution is coarse (42 shifts). No ENSO/IOD/SAM conditioning or explicit low-frequency common-driver control has been run; those are residual scientific follow-ups.
