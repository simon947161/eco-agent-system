# SAT-OBS-001 product evidence matrix

**Status semantics:** product access status is not sample evidence. Every sample is NOT_RUN. No live connection, product query, or observation bytes are claimed. Official JAXA notice dated 2026-12-09 states EORC services suspended following unauthorized access; use published alternatives only and do not bypass controls.

| Source/product | Variable / units | Native space/time / caveat | Access, licence, site status | ClimateOS/HEAT use |
|---|---|---|---|---|
| P-Tree Himawari AHI SWR | Surface shortwave component, W/m² | ~5 km; 10 min/hourly product variants; nominal disk includes four sites | Registration; EORC P-Tree/FTP suspended per status notice; sample NOT_RUN; terms need acceptance review | Potential radiation input; SWR alone is not net radiation. |
| GSMaP gauge_NRT | Rainfall rate, mm/h | 0.1° (~10 km near Australia), hourly; NRT around 4h | EORC/FTP suspended. Earth API aggregate daily/half-month/monthly records are a different cadence, not equivalent hourly fallback. NOT_RUN | Rain input for WaterOS/WHH; gauge-adjusted satellite estimate, not point gauge truth. |
| JASMES SWR | Shortwave radiation, product units | ~5 km global; cadence product-specific | Direct service not available in audit; metadata/terms incomplete; NOT_RUN | Radiation component only; source/version/QC needed. |
| JASMES LST | Land surface temperature | ~5 km; cloud gaps | Research only; no sample. Not near-surface 2m air temperature. | Surface boundary proxy; cannot infer heat demand/device surface state without local validation. |
| JASMES PTW / NDVI / WST | Column water vapour / vegetation index / stress index | ~5 km product-dependent | No sample; product definitions/terms need per-layer verification. | PTW ≠ near-surface humidity or rainfall; NDVI/WST ≠ ET or root-zone moisture. |
| AMSR2 / AMSR-E / AMSR3 | Microwave soil moisture and other mission-specific products | Swath/overpass; common global daily SMC product approx 0.1° | EORC service suspended; G-Portal alternate candidate; account/product terms and sample not tested. AMSR-E/2/3 are not interchangeable. | Surface soil moisture may inform land state with QC; not root-zone moisture or thermal conductivity. |
| EarthCARE CPR/ATLID/MSI/BBR | Cloud/aerosol profiles; radiation flux products | Orbit swath; MSI ~500 m sampling/150 km swath; BBR ~10×10 km; profile/orbit segments, not continuous station series | EORC suspended; no data sample. Product/algorithm/license details vary. | TOA ALL_RAD flux is not surface net radiation or H/LE/G; profile evidence can contextualize clouds/aerosol. |
| JAXA Earth API | Public COG/STAC catalog, 100+ datasets; includes lower-cadence GSMaP summaries and LST/NDVI layers | Dataset-specific; select by STAC assets/geometry/time; cloud gaps and native cadence retained | Active documented alternative, no API key/quota stated on landing page; per-dataset license, AS IS. Query/sample NOT_RUN. | Future fallback only after product id, licence, values, QC and timeline verified; never silently replace native GSMaP hourly series. |
| G-Portal | JAXA distribution catalogue | Product-specific | Listed as available by JAXA status; sample/auth path not tested. | Candidate fallback, NOT_RUN. |
| GEMS (GK-2B/NIER) | Trace gases/aerosols | 5–45°N, 75–145°E | Four sites around 35–37°S lie outside nominal coverage. Not the same as a JAXA resource. | NOT_APPLICABLE to these sites. |
| IMSR | unresolved | Unknown | identity/data product unknown | UNVERIFIED; do not map to a guessed product. |

## Additional candidate sources requested by #227

| Candidate | Role / current status |
|---|---|
| BOM observations/radar and AWS | Independent rainfall and weather validation; candidate only, licensing/API/station data not inspected in this package. |
| SILO | Gridded/point historical climate series; candidate, not fetched; product provenance and gap-filling/estimation must be retained. |
| GA GNSS | ZTD/PWV complementary column moisture; see A/B dossier. No real sample. |
| ERA5-Land | Reanalysis constrained estimate for land surface; not observation. Existing four-site map remote snapshot metadata checked separately; no new full reanalysis download. |
| DEM | Terrain geometry for site support/downscaling; exact product licence/datum needed. |
| OlmoEarth | Embeddings/model assets. Vernier/OlmoEarth terms impose restrictions; no weights or embeddings downloaded. |
| JAXA Earth Dashboard | Service listed available; browse-only candidate, no API/data adapter or sample tested. |

## Four sites and scale reconciliation

Dinner Plain, Batlow, Tumut and Wagga Wagga fit nominal Himawari/JASMES/GSMaP Australia coverage, but actual pixel validity, cloud/terrain coverage, overpass and product sample were not measured. A nominal footprint is not evidence of usable data. The latest remote four-site archive readback before package creation was ERA5 reanalysis, checkedAt 2026-12-11T21:36:42Z and history as-of 2026-12-12; this is a constrained estimate and says nothing about satellite availability or ground truth. No archive update was performed.

## HEAT-001 mapping

SWR → one incoming surface energy term; add reflected SW and longwave in/out for Rn. EarthCARE top-of-atmosphere flux ≠ surface Rn. LST ≠ 2 m air temperature. GSMaP rain ≠ local gauge. AMSR surface moisture ≠ root-zone moisture. Satellite/column water vapour ≠ ET/latent flux. These data may become contextual atmospheric/land boundary inputs after source-level QC and approvals. They cannot determine industrial waste heat, cooling tower duty, HVAC/cold-store load, hot-water flow or plant COP. Frozen HEAT-001 P1/L2 inputs and conclusions remain unchanged.

## Official sources

[JAXA status](https://earth.jaxa.jp/service-status/en.html) · [JAXA Earth API](https://data.earth.jaxa.jp/en/) · [P-Tree catalogue](https://www.eorc.jaxa.jp/catalog/details/91) · [P-Tree terms](https://www.eorc.jaxa.jp/ptree/terms/) · [GSMaP guide](https://sharaku.eorc.jaxa.jp/GSMaP/guide.html) · [JASMES products](https://www.eorc.jaxa.jp/JASMES/data/index.html) · [AMSR products](https://sharaku.eorc.jaxa.jp/AMSR/products/) · [EarthCARE products](https://www.eorc.jaxa.jp/EARTHCARE/data/product/index.html) · [EarthCARE terms](https://www.eorc.jaxa.jp/EARTHCARE/term/index.html) · [GEMS coverage](https://nesc.nier.go.kr/en/html/cntnts/72/satellite/payload.do)
