# Data readiness and reproducible evidence audit
2026-12-08 Australia/Sydney · existing public artifacts only

## 1. Daily data branch is not a local observation directory

`data/climateos-four-site-daily` is a **Git branch**. At inspection its HEAD was `be9448ab4d05e2a3eed40c0d5667e5b1dfbb7cb6`; the artifact is [docs/research/four-site-drought/live.json](https://github.com/simon947161/eco-agent-system/blob/be9448ab4d05e2a3eed40c0d5667e5b1dfbb7cb6/docs/research/four-site-drought/live.json), Git blob `ff270e3f768f1c583c4b2f6e04d316f48a623829`.

The local audit reads those published bytes, not the Windows collector or scheduler. The 45,786-byte Git blob was matched after removing a transfer-introduced extra trailing newline. Input gzip SHA256 and all four raw response SHA256 values match the embedded receipt. Initial newline mismatch and corrected verification are documented in [receipt](EXECUTION_RECEIPT.md). Raw public data remains in its existing branch; no second maintained copy is committed here.

| Timestamp / field | Actual value and interpretation |
|---|---|
| checkedAt | 2026-12-06 21:41:50 UTC = 2026-12-07 08:41:50 AEDT, last check recorded in the inspected artifact |
| history retrieved_utc | 2026-12-06 21:42:05 UTC; retrieval can finish after check-start timestamp |
| history asOf / cutoff | 2026-12-07 / 2026-11-30 UTC; “as of” is not the last observation |
| displayed history | 84 consecutive UTC days, 2026-09-08–11-30 |
| source request interval | 2026-08-03–12-06, 126 daily labels/site |
| weather validAt | 2026-12-06 21:30 UTC = 2026-12-07 08:30 AEDT; model current conditions |
| history model | ERA5 via Open-Meteo Historical Weather API; recent_only true; baseline null |
| p1Review | Points to fixed PR206 SHA; artifact's “verified” label does not replace this audit or Founder decisions |

The `receiptSha` field equals the recorded **diagnostics.json** digest, not a digest of the receipt itself. That full diagnostics file is not embedded, so this audit checks the input chain and 32 direct raw-to-view array mappings; it does not claim to have independently reproduced that diagnostics digest or every derived curve.

## 2. Missingness, support and coordinates

Each site has 120 non-null of 126 source days in nine fields, and 119/126 in maximum temperature. The six recent missing days are outside the displayed cutoff; maximum temperature also lacks 2026-11-30 inside the displayed window. For each site the nine other variables have 84/84 displayed values; maximum temperature has 83/84. No duplicate displayed/source dates were detected. Full per-variable dates/units are in [live_audit.json](evidence/live_audit.json).

| Canonical representative | Requested latitude, longitude | Returned ERA5 grid latitude, longitude / elevation m |
|---|---|---|
| Dinner Plain | −37.0230, 147.2410 | −37.00, 147.25 / 1588 |
| Batlow | −35.5199, 148.1472 | −35.50, 148.25 / 775 |
| Tumut | −35.3002, 148.2251 | −35.25, 148.25 / 277 |
| Wagga Wagga | −35.1082, 147.3598 | −35.00, 147.25 / 183 |

These are representative points and model grids, not surveyed farms or instrument heights. Source units include rain/ET0 mm per daily accumulation, volumetric soil water m³/m³, pressure hPa, wind km/h, direction degrees, VPD kPa, shortwave MJ/m² and temperature °C. Current Field adapters would need explicit unit and interval conversions. `soilDaily` is model 0–100 cm volumetric water ×1000 mm, not an independently measured depth profile.

All four current-weather records have five non-null values, but the live artifact does not retain their complete raw provider response/hash or a historical sequence of immutable forecast issue/lead/valid-time pairs. No forecast scoring is justified. A single current snapshot cannot prove daily scheduler continuity. Historical #122 Windows findings are cited as dated reports only; present host collector state was deliberately not inspected under #210.

## 3. Existing P1 results to preserve, not rerun

[PR206 fixed report](https://github.com/simon947161/eco-agent-system/blob/c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8/docs/research/four-site-drought/p1/FOUNDER_ZH.md) documents:

- SILO four-point ten-variable daily sample 2026-08-27–11-30, 96/96 days; 1,655 monthly rain values from 1889-01–2026-11. These are upstream documented counts, not newly fetched data.
- UTC versus 09:00 observing-day alignment changes daily rainfall comparisons materially. Do not equate an apparent source bias with climatic bias.
- Dinner Plain lies in Mitchell–Thomson, separate from the NSW Murrumbidgee river region. Batlow/Tumut have some shared downstream topology; a continuous path to the Wagga representative point was not established. Tumut/Wagga gauges are upstream of the representative weather points.
- Tumut's two matched wet-minus-dry flow-response differences change sign at an alternative gauge. Daily mean flow response is not a measured flood crest.
- Three NSW representative points are built-up in WorldCover2021; Dinner Plain is tree cover. Only three of eight site-weeks passed the chosen vegetation QA/minimum-day criterion. No pasture mass or ecological-health conclusion.
- Six gauge samples span 98 dates; rating/qualifier and management uncertainty persist. Alternative stations, snow inputs, fire-layer coverage errors and soil missingness are retained as counterevidence.

This means sparse point data support diagnostics and experimental design but not a spatial ecological contour or validated drought–flood causal rule.

## 4. Candidate intake register and gate

Exact URLs, rights/access distinctions and per-source limitations are in [sources.json](sources.json). “Metadata readable” and “upstream source register read” are different evidence states. No new bulk environmental data were downloaded.

| Source family | Potential role | Admission still needed |
|---|---|---|
| SILO / BOM station data (S06/07/23) | Long climate reference and independent station checks | Variable/day definitions, station moves, interpolated flags, revisions and rights; SILO and ERA5 may share assimilated observations |
| ERA5 and current forecast (S11) | Atmospheric/soil context and reproducible baseline | Reanalysis class, revision vintage, actual availability time; no independent truth from the same model |
| Farming Forecaster (S12) | Potential depth-resolved paddock validation | Named site/depth/period, permission, raw QC and independence; no public data export licence verified |
| FeedWatch (S01) | Rainfall-only method baseline | Current primary method and exact tie/season rules; subscriber data excluded |
| DEA Landsat / Sentinel (S13/14) | Surface-water extent and ecological context | Acquisition/QA/cloud availability; Sentinel NRT is explicitly provisional; not flood depth/velocity |
| DEM and Geofabric (S15/16) | Routing support and terrain | Datum/CRS, bare earth versus DSM, flow topology and obstructions; do not treat geometric connection as active flow |
| WDO / WaterNSW and Victorian gauges (S24) | Independent stream response | Qualifiers/ratings, subdaily support, releases/abstractions and source-specific licence |
| SoilGrids / SLGA (S17/25) | Soil texture/SOC/background uncertainty | SoilGrids API currently paused; SLGA upstream 401 retained. No retry/bypass. Neither is a site salinity time series |
| Groundwater Explorer (S18) | Water levels and salinity context | Bore datum, screened depth, temporal coverage/QC and provider-specific rights; series not acquired |
| Argo + ocean/atmospheric indices (S19/10) | Ocean thermal context and teleconnection hypotheses | QC mode/version, profile support and uncertainty; no direct local forcing or all-to-all correlation |
| NOAA NDVI (S26) | Vegetation proxy comparison | QA, sensor continuity, season/cover/reference ecology; not pasture production or biodiversity |

**Readiness:** existing frozen public inputs are suitable for reproducing their original bounded diagnostics, subject to their gates. Independent depth-resolved ecological validation, flood routing/inundation, salinity dynamics and general contour skill are DATA_NOT_READY. Prioritize the measurement that discriminates competing hypotheses, not another broad data lake.
