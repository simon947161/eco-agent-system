# Read-only integration audit | 2026-12-16 UTC

Fixed main 9eb7577e145e76161f9f1cd8509348b19c2904cc. Checked the 677-entry recursive tree and project README. File names did not expose the Explorer layer registry, AEMO time series, HEAT-001, CarbonOS, BuildingOS, WaterOS or AI-WATER numerical APIs. WaterNSW evidence admission is not a generic cooling-water API. These interfaces remain BLOCKED here, no claim about unrelated private repositories. W1 offers hourly kW, kWh and kgCO₂e for future load review. W2 offers zone heat balance W and endpoint temperature. W3 offers thermal power and separate water fluxes. All are quarantined research outputs. No registration as observations, model inputs, validation samples or scheduled tasks.

| Open upstream | Fixed HEAD and actual read | Result |
|---|---|---|
| #217 Draft | a4c360f9b5a2699f7739b8dacc44983df9e07f5b · docs/research/relationship-explorer/{engine.js,layer_registry.json,evidence_catalog.json} | checkLayer on original ERA5 daily rain support succeeds. CSC sidecar metadata returns DATA_NOT_READY for all 16. Validation gate BLOCKED. |
| #220 Draft | d99b035bdceb7a3daaba66c7885d71f04be50586 · docs/research/four-site-website-p1/{adapter.js,contract.js} | checkSupport on original registry succeeds. All 16 CSC records rejected at SOURCE_ADMISSION as intended. Actual adapter flag defaults off. No packet identity fabrication. |
| #231 Draft | ce26645cc10e163de149575b2a1d789091d2ef32 · climateos-earth-monitor-001/benchmark_era5_baselines.py | Daily reanalysis baseline, incompatible with hourly zone weather. |
| #233 open | 54849da9952d12d58d69a92208cecb1e2bff8205 · gtc-001/gtc_teleconnection.py | Monthly rainfall synchrony pilot, no hourly load input. |

Also checked PR status for #218 and #221, both open Draft. The original #216 and #230/#232 research links and R0 audit remain in force. Use ../adapter.js with ZIP data.json only in a separate knowledge view. Default off, metadata-only, no numerical forcing. Remove the optional view and r1 directory to roll back. Original files untouched. Tests used pinned source modules only in temporary directories, no cherry-pick. No end-to-end four-site UI regression or production integration.

For reproduction, place the two #217 files engine.js and layer_registry.json in UP/217 and #220 contract.js in UP/220 outside the repo. The script checks exact SHA256 before requiring each module. With ZIP extracted in OUT, run node test_upstream.cjs UP OUT/data.json. This checks the real modules' acceptance boundary only.
