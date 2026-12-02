# P1 execution receipt · 2026-12-03 Sydney

| Check | Observed |
|---|---|
| Parent | P0 head `86fc57dba0d6da357888932c2f7f2bbaa7ef6bb3`; [first ACK on #203](https://github.com/simon947161/eco-agent-system/pull/203#issuecomment-7357997803). P1 is a child of that commit. |
| Daily/archive comparison | Four unchanged coordinates, 96 local-labelled SILO days × 10 variables × 4 cells = 3,840 native values. Frozen P0 common cutoff 2026-11-25 UTC. Daily/hourly date alignment is explicit. |
| Historical subsets | Four 1,655-month rainfall series; 30 same-ending historical months per climatological comparison. Ten same-season daily reference years for each 84/28-day rainfall and reference-ET calculation. |
| Acquired public inputs | 49 SILO recent/monthly objects: 94,616,228 range bytes; 20 same-season objects: 109,076,000; 99 earlier monthly objects: 82,427,400. NOAA-20 trial: 13 daily granules, 16,968,105 range bytes. These are measured response payloads for those sources, not an all-service or billing total. |
| Geographic and streamflow evidence | Four point-in-polygon assignments, two river regions, six real gauging nodes, six preserved 98-value WaterML series. Regulated river comparisons and a mapped downstream receiving gauge are identified separately. |
| Event and vegetation outcome | 35 station-events, 9 non-reused within-site pairs. Peak lag checked at 0, 1 and 2 days. 3 of 8 station-weeks meet the NDVI quality/count rule. |
| Public raster | Original SILO monthly GeoTIFF sha256 in [tile metadata](../sample/tile.json). November four-cell samples agree with independently read annual NetCDF to within 0.051 mm. |
| Byte integrity | [Frozen input digests](../inputs.sha256.json) cover the 20 P1 sample files plus P0's archive. P0 input SHA-256 `dff62ac6fa7e088e5d5ea970479cf7a3aba92d696c29ba6c237f9c13c5cb8e62`. P1 sample directory 696,837 bytes. |
| Validation | **12 P1 + 4 P0 tests passed.** Offline replay returned identical parsed JSON; four SVGs reproduced byte-for-byte. The four figures were also rendered and inspected. Test names, runtime versions, time and output hashes are in the [machine receipt](validation.json). Recheck with `python validate.py` from `p1/`. |
| Daily cost | Four cells × ten variables, 81 HTTP ranges, 1,482,850 returned bytes in 6.31 s during the measured one-day trial. [Receipt](daily-cost.json). Manual one-day mode permits at most 150 requests and 2 MB of successfully read data across ten objects. Historical reads are separate; there is no recurring job in P1. |
| Limitations of execution | The DELL-DORA output path was unavailable on this research host. No evidence of its December uptime was inferred. P1 uses the frozen repository input and writes only to its research directory. No private FeedWatch TIFF/API or Council data was requested or used. |

The public acquisition commands are in the [runbook](../README.md). New retrieval timestamps and upstream revisions are expected to differ; the scientific replay is the offline path. The full Git commit and PR are recorded in the GitHub delivery receipt outside this immutable commit.
