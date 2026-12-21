# Descriptive query protocol and scientific limits

Fixed source: daily branch commit `a9cd38c97281825b61ddd0b25a74dc2fbdeab787`, `live.json` blob `485f1aa81950e8042fb166aeb44c84a053db8f67`. Its 84-day display spans **2026-09-09 through 2026-12-01 UTC**. The longer embedded raw archive is preserved for lineage, but is deliberately not used to expand the analysis after seeing results. There are 336 potential site-days, and maximum temperature is missing at all four locations on December1. Raw/view parity is checked for eight arrays per site.

The fixed demonstration selects daily maximum temperature20±2°C, condition-day total rainfall0–1mm inclusive, API-returned elevation0–2000m, Southern Hemisphere spring SON. Compare soil daily mean storage at the same location on `t + lag`, for lag0/7/30/90 calendar days. Response is a later **level**, not a measured change from baseline or a causal response. At zero lag it is contemporaneous. Soil storage follows the existing map's 0–100cm modeled volumetric content ×1000mm; it is not a 10cm probe or the original DESF 0–90cm target.

Each run first forms all exact-date pairs with finite condition temperature/rain, response, and elevation. It then splits this eligible pool into matched and nonmatched complements. The all-eligible baseline includes both. This is condition filtering, not propensity matching, pairwise matched controls, or randomization. Each excluded row gets the first applicable reason: missing lag date, missing condition, missing response, missing elevation. Counts reconcile to considered rows; this precedence is not a census of all overlapping defects.

Group by canonical site or by API elevation `<500`, `500–<1000`, `≥1000m`. API response elevation, DSM surface height, surveyed site elevation and native ERA5 orography are different supports. The last two are unknown here; selecting them gives `NOT_IDENTIFIABLE`. The API field's terrain semantics require confirmation before elevation-effect interpretation. The two upper bands contain one site each, so site and elevation are confounded.

Output: exact per-pair dates and values; n; unique dates/sites; actual date lists and endpoints; mean/min/max; matched minus nonmatched descriptive difference; unit/depth/source and exclusions. A date range is not a claim of complete overlap; the explicit date arrays define the overlap. Calendar joins do not use row shifts or interpolate gaps. The 90-day query has no pairs in an84-day window and reports **NOT_IDENTIFIABLE**, with null means. An extreme fixed empty-condition query reports **EMPTY_MATCHES**, also with null means.

Five fixed queries were written before the first script run: four lags plus one empty-match check. They are **not externally preregistered**. Browser interaction tests use additional fixed control changes for software verification; these are not independent environmental experiments. No correlation ranking, fitted model, p-value, confidence interval or claim of forecast skill is produced.

## Interpretation boundaries

- Serial autocorrelation, spatial correlation, shared ERA5 drivers/parameterization and seasonality violate independent-row assumptions. We do not treat n as an effective sample size or calculate iid standard errors.
- Changing lag changes which dates and sites satisfy eligibility/matching. A lower mean at longer lag is not a within-sample drying rate; aggregate comparisons can reverse within-group patterns.
- Four representative points cannot support an arbitrary continuous environmental field, contour boundary, elevation response law or causal inference. No spatial interpolation is performed.
- Independent observational soil truth, calibration and measurement epochs, matched support, held-out events and scientific review remain absent. No validation eligibility is granted.
- Current model weather and forecast archive metadata remain separate. There is no immutable issued-forecast/verification evaluation here.
- The prior DESF P1 null contour increment is retained. C1 and original P2-B remain frozen; the new exploratory track cannot bypass those gates.

## Next scientific gate (proposal only)

First review semantics and four-site question usefulness. Then separately authorize source-specific licensing and support assessment for independent, colocated evidence; explicitly record common upstream sources. Only after those gates should an approved protocol define event groups, seasonal/initial-condition controls, train/validation/test separation, autocorrelation-aware block sensitivity, multiple-comparison policy, and out-of-sample scientific acceptance. No event threshold or validation outcome is invented in this prototype.
