# Master research plan — CLIMATEOS-EARTH-MONITOR-001

## Scope and deduplication

Issue [#230](https://github.com/simon947161/eco-agent-system/issues/230) is a half-day, A$0 bounded research authorization. Related work already exists: #228/#229 investigate atmospheric/GNSS and satellite observations; HEAT-001 #184/#186/#187/#189–191 are frozen, audited, contract, and synthetic-model work; #203/#206 hold four-site drought/map and refresh work; #211–215 cover DESF; #217–218 Relationship Explorer; #220–222 system resilience and assistant architecture. This package indexes relationships and performs only a baseline check over an already archived small ERA5 payload. It creates no alternate production service and changes no prior result.

## Work packages and status

| Package | Finding | Status |
|---|---|---|
| A Global data | ERA5-Land has direct global land coverage and stable documented cadence. CMA-RA V1.5 metadata are not sufficient to establish Australia coverage or access/licence; do not admit until sample/licence are verified. JAXA product/API service status needs source-specific recheck before use. | Source review; no new download |
| B OGWD | A conference talk title verifies that the OGWD–ENSO-nonlinearity question is being studied; it does not substantiate a result. Global mountain-removal experiments confound OGWD with thermal/frictional/resolved effects. | Evidence-bounded review |
| C WorldMonitor | Useful data operations patterns (single scheduled publisher, freshness manifest, atomic activation, stale-on-error) are documented. AGPL app and paid data APIs are not suitable for copying/consumption under A$0. | Architecture/license/security review |
| D Time series | Reproducible persistence/trailing-mean baselines computed on four-site archived ERA5 daily data. TSLib not installed or executed. | Baseline complete; AI benchmark blocked by independent observations, longer history, and approved environment |
| E Physics + AI | Compare prediction skill against independent observations while auditing units, conservation/residuals, calibration and out-of-regime uncertainty separately. | Validation protocol proposed |
| F Four-site continuity | Current HTML is frozen inline data. A PR-only schedule emits temporary artifacts, is not on the default branch, and has no map publication step. This is the primary update break. | Read-only diagnosis; repair proposal only |

## Evidence standard

Each claim is labeled as verified source metadata, observed repository state, computed result, or hypothesis/proposal. No synthetic values are passed off as observations. Historical reanalysis, forecast archives, station observations, and interpolated SILO grids remain separate source classes.

## Reuse architecture

ClimateOS owns source adapters and manifests. Existing Eco Engine consumes validated, versioned snapshots; DESF and Relationship Explorer consume typed relationships and provenance; four-square map reads a published, immutable snapshot manifest and displays source-specific age/status. Model outputs must cite source version and execution receipt. The proposal is additive and does not alter HEAT-001 equations, inputs, thresholds, or findings.
