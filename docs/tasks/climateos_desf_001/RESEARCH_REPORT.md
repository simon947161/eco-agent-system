# Scientific findings, uncertainty and falsifiable questions
2026-12-08 · P0 only · SCIENCE_PENDING

## 1. What the audit establishes

**Observed in repository artifacts, not environmental ground truth.** PR #155 remains Draft at `a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30`. Its shared field/state, component ports and typed graph are usable architectural references. Its successful CI is an engineering result. [Static source audit](evidence/reuse_audit.json) independently matches 14 current/historical source digests; no model or legacy test suite was run. Details and the PR152/PR155 distinction are in [dependency index](DEPENDENCY_INDEX.md).

**Observed in current public data bytes.** The daily data branch snapshot `be9448ab4d05e2a3eed40c0d5667e5b1dfbb7cb6` contains ERA5-derived history and a separate Forecast API current estimate. The 84 displayed days span 2026-09-08–11-30 UTC. Every site's maximum temperature is missing on 11-30. No station-observation or forecast-skill claim follows. [Independent audit](evidence/live_audit.json)

**Inherited, fixed research evidence.** Founder accepted the bounded four-site P1 at PR #206 `c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8`; acceptance does not authorize production integration. Its alternative-gauge sign reversals and land-cover/vegetation gaps are evidence against simple ecological or flood narratives. We read the report, source matrix and validation artifact; we did not reacquire its source data or rerun P1. [Acceptance](https://github.com/simon947161/eco-agent-system/issues/122#issuecomment-7359175831)

**New current-source correction.** GB/T 20481–2026 is the current Chinese meteorological drought standard, effective 2026-07-01 and replacing 2017. The official catalogue verifies status; the full coefficient table was not available through the text retrieval used here. The 2017 coefficients must not silently become a current Australian model. [Official record, S04](https://std.samr.gov.cn/gb/search/gbDetailedCNF?id=4E64ADE730B48554E06397BE0A0AB633)

## 2. Definitions must precede indicators

| Concept | Operational meaning for this research | Evidence needed; invalid shortcut |
|---|---|---|
| Aridity | Long-term climatic water limitation relative to atmospheric demand | Multidecadal P/PET or comparable climate characterization with PET method; not a current drought declaration |
| Meteorological drought | Unusually low precipitation or climatic water balance for location, season and chosen duration | Stable reference distribution, complete accumulation, uncertainty; does not imply soil/stream response |
| Hydrological drought | Deficit in river flow, groundwater or storage relative to an appropriate regime | Gauges/levels, upstream management and lag; local rain alone is inadequate |
| Root-zone water stress | Water availability/uptake insufficient for a specific vegetation type and phenological stage | Depth-resolved water potential/content, rooting, demand and species response; ET0−P is not storage change |
| Ecosystem degradation | Persistent loss of function/condition against a suitable ecological reference | Biodiversity, soil condition, disturbance and recovery evidence; low greenness alone is insufficient |
| Salinity | Dissolved-salt condition in a specified soil extract/water sample | EC at reference temperature, extraction method, units, ion composition if needed; neither necessary nor sufficient for drought |
| Flood hazard | Probability/intensity of inundation, depth, velocity or duration in a defined place | Rainfall intensity, channel/storage/routing and terrain; runoff itself is not inundation |
| Flood risk | Hazard combined with exposed people/assets/ecosystems and vulnerability | Exposure and vulnerability, not just a water index |

These are research definitions and measurement choices. No universal parcel-level score has been identified. Drought indicators are useful proxies with distinct supports; WMO SPI guidance and developer SPEI guidance explicitly motivate multiple accumulation scales and careful interpretation. [S02](https://www.droughtmanagement.info/literature/WMO_standardized_precipitation_index_user_guide_en_2012.pdf) · [S03](https://climatedataguide.ucar.edu/climate-data/standardized-precipitation-evapotranspiration-index-spei)

## 3. Rainfall-only, SPI, SPEI and MCI comparison

| Candidate | Inputs and temporal meaning | What it can test | Limitations / readiness |
|---|---|---|---|
| Persistence and seasonal climatology | Last admitted state; training-period seasonal distribution | Whether any complexity adds held-out skill | Must use information available at forecast issuance |
| FeedWatch-like rainfall rule | Public-method candidate: 30-month cumulative rain; separate 12-month seasonal failure | Long-memory precipitation classification and entry/recovery hysteresis | Current FeedWatch page unavailable via web tool and host DNS. Rules below are inherited from PR206, not newly certified as the platform implementation |
| SPI | Fit a precipitation distribution for a fixed accumulation and calendar season; account for zero rainfall; transform probability to standard-normal scale | Precipitation rarity at 1/3/6/12/24/30-month supports, select few a priori | Distribution/record-length/zero-mass sensitivity; no evaporative demand, soil or human withdrawals |
| SPEI | Standardize accumulated P−PET; freeze PET formula and calibration | Does evaporative demand improve held-out stress discrimination? | PET is not actual ET; sparse radiation/wind/humidity can bias PET and trend sensitivity |
| Chinese MCI | Composite of recent weighted precipitation, moisture balance and longer precipitation windows | A comparator after edition, coefficients and regional/seasonal support are verified | 2026 official status verified; primary coefficient-table verification incomplete; no Australian coefficient assignment or executable MCI |

PR206's independent reconstruction used 30 months, three consecutive complete months at or below P10 to enter and three above P25 to exit; its 12-month rule used two months at/below P15 and two above P20. These are **upstream implementation details**, not evidence that our output equals FeedWatch. Tie handling, all-month versus same-calendar-month reference and platform internals matter. A 30-month window has overlapping samples; 1,626 windows are not 1,626 independent drought events. [PR206 method](https://github.com/simon947161/eco-agent-system/blob/c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8/docs/research/four-site-drought/p1/FOUNDER_ZH.md)

Historical 2017 MCI documentation describes `Ka*(a*SPIW60+b*MI30+c*SPI90+d*SPI150)`, with broad regional weights (0.3,0.5,0.3,0.2) or (0.5,0.6,0.2,0.1). These are **superseded historical context**, not approved parameters. Secondary 2026 listings report revised provincial weights and adjustment factors in Annex F. Their exact numbers are excluded from our schema pending primary-table checking. Lack of that table blocks MCI computation, not this P0 report. [S04 official full-text entry](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=048611F6E775EAB17EE4EE05212FA197) · [historical 2017 text, S05](https://www.eia543.com/documents/01%E6%B0%94/%E6%B0%94%E8%B1%A1%E5%B9%B2%E6%97%B1%E7%AD%89%E7%BA%A7%EF%BC%88GB%20T%2020481-2017%EF%BC%89.pdf)

Daily observations support aggregation; a rain total cannot recover a storm hyetograph. Flood work requires subdaily rain/flow at a time step justified by catchment response. Calendar day, 09:00 observing day, UTC and DST must be preserved separately. Neither current incomplete months nor retrospective reanalysis revisions may leak into a prospective forecast.

## 4. Physical chain, mechanisms and time scales

**Established mechanism framework, site-specific strength unvalidated.** Ocean heat content and circulation redistribute energy over seasonal to decadal and longer scales. Tropical SST gradients, winds, evaporation, convection and pressure patterns interact; ENSO/IOD affect probabilities of regional weather, not a deterministic rain amount for one parcel. SAM alters the latitude/intensity of Southern Ocean westerlies and frontal influences, with season-dependent regional consequences. Atmospheric moisture transport, uplift, fronts and convective processes then act over hours–days; catchment routing acts over minutes–weeks; soil/groundwater and vegetation recovery may retain months–years of memory. [BoM drivers, S10](https://www.bom.gov.au/climate/about/) · [BoM joint ENSO/IOD](https://www.bom.gov.au/climate/iod/content/years-iod-enso.html)

A statistical index is dimensionless or an SST anomaly, not a water/energy flux. A physical moisture-budget model needs humidity, wind, pressure, storage and boundary transport. Treat ENSO/IOD/SAM as context or candidate predictors until a scale-compatible model and held-out validation justify more. Do not add their separate correlations as independent causes: they may share drivers or covary.

At land surface, partition precipitation among interception, infiltration, surface storage/runoff, drainage, lateral exchange and evapotranspiration. Vegetation, soil structure, rooting, antecedent wetness, snow, irrigation, groundwater and disturbance modify that partition. Intense rain can exceed infiltration on a dry surface; saturated soil can generate runoff at lower intensity; upstream inflow or reservoir release can flood a locally dry place. Fire-related repellency, compaction and crusting are hypotheses requiring measurements, not default explanations.

Native dryland dormancy may be adaptive. Recovery should include reference-community composition, habitat, soil protection and hydrologic function, not maximum NDVI. Carbon loss and salinisation can accompany disturbance but cannot define all droughts. Industrial heat enters the local energy budget at a measured boundary; it must not be used to infer global attribution or erase water/carbon tradeoffs.

## 5. HEAT evidence correction and accounting

The 2023 heat inventory reports approximately 89/6/4/1% ocean/land/cryosphere/atmosphere for 1971–2020. The 2026 indicators paper reports 2006–2025 EEI of 1.04 [0.82,1.25] W m−2. Its 2021–2025 total is estimated from ocean heat change scaled using a 91% ocean share because the other component inventories stop at 2020. These are distinct periods and methods, not a new directly measured universal partition. [S08, abstract and §6](https://essd.copernicus.org/articles/15/1675/2023/) · [S09, §6 / Table 4](https://essd.copernicus.org/articles/18/3889/2026/)

For an illustrative area 5.101e14 m², 18.4 TW/area = 0.03607 W m−2; 1.04 W m−2 corresponds to 530.504 TW; their ratio is 3.468%. It is a scale comparison, **not warming attribution**. The earlier 39% claim also cannot establish causation. Do not add ERF to an already observed net TOA imbalance, or add gross terminal heat on top of an inventory change that already contains it. Energy consumption, conversion losses, redistributed solar energy, useful recovered heat and net additional input to a selected boundary require separate ledgers and transfer IDs. [Fixed existing HEAT audit](https://github.com/simon947161/eco-agent-system/blob/de0b951e5644696e956c20cc03ab848e5742be70/docs/tasks/climateos_heat_001/HEAT_001_P0_DIMENSIONAL_AUDIT.md)

#204's Shenzhen temperature/electricity claims are not transferred to these four sites. The PNAS DOI was located in an institutional search result, but primary full-text values remain unverified here. The GSHP review's bibliographic identity is supported by IEA DHC; the excess-heat review publisher text supports constraints of temperature, timing and spatial scale. Their site-specific benefits and the claimed study count remain outside this audit's verified conclusions. Fraley v2 and the claimed WMO 2026 full partition are unresolved; no access bypass or new L2 calculation occurred. [S20–S22](sources.json)

## 6. Candidate contour hypothesis

Let X(x,y,z,t) contain physically named state variables; fluxes and fixed/categorical context remain typed separately. For a specified response and reference ecosystem, a candidate diagnostic R may define Γk(t) = {x : R(x,t)=k}. R may instead be a vector with several response surfaces; we do not assume an ordered universal health scalar.

Contours may split, merge or disappear, depend on season and direction of approach, and have uncertainty bands. A boundary's movement need not imply material transport: a diagnostic threshold can be crossed locally at many places. Four isolated points cannot identify a unique continuous contour; interpolation adds assumptions, not independent observations.

**H1:** gradients, connected upstream conditions and lagged states improve held-out onset/recovery forecasts beyond point histories and rainfall indices. Falsify by pre-registered proper-score/decision-utility comparisons with equal data access and effective complexity controls.

**H2:** a universal scalar ranks stress and recovery consistently across native dryland, pasture and riparian reference states. Reject if ranking reversals, calibration failures or information loss persist; retain a vector of endpoints.

**H3:** antecedent moisture interacts with intensity and routing. Falsify a monotonic “drier always worse” or “wetter always worse” rule using alternative gauges, dry high-intensity storms, regulated reaches and null events. PR206 already supplies direction-changing counterexamples.

**H4:** targeted interventions improve a declared ecological response without unacceptable downstream water, thermal, carbon or biodiversity tradeoffs. This is a future counterfactual study, not a recommendation to irrigate, plant, drain or alter land use now. See [validation and intervention design](VALIDATION_PLAN.md).
