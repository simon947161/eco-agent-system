# Offline research proposal · default OFF
Evidence snapshots are unmerged dependencies. No registry, live writer or dashboard change.

Lineage | Exact path at pinned PR | Reuse and gap
---|---|---
#230/#231 ce26645cc10e163de149575b2a1d789091d2ef32 | docs/research/climateos-earth-monitor-001/SOURCE_REGISTRY.csv | source/product/coverage/cadence/representation/access_status/license_or_terms/decision/reference. Limited ERA5 baseline. [Research accepted only](https://github.com/simon947161/eco-agent-system/issues/230#issuecomment-7660728489), no continuity claim
#216/#217 a4c360f9b5a2699f7739b8dacc44983df9e07f5b | docs/research/relationship-explorer/evidence.schema.json and layer_registry.json | schema_version, as_of, scope and assets catalogue. Index provenance separately from admission. No lag causality
#220 d99b035bdceb7a3daaba66c7885d71f04be50586 | docs/research/four-site-website-p1/contract.js and adapter.js | fixed four coordinates, schema1 temporal checks, ERA5 receipt and commit/blob/SHA256 checks. Monthly payload needs separate version. Preserve default off, validated candidate render, atomic swap and offline rollback. Browser/staging HOLD
#210/#215 e30d6b458d579cb1bb101b2e293a26110957180b | docs/tasks/climateos_desf_001/c1_gingin/prerequisite_gates.json | prerequisite failures persist, no soil moisture validation inferred
main 5b595995bd49403b403b420ef7e26fa664353e89 | cczps_lite/contracts/environmental_coupling_relation.schema.json | retain evidence_sources, states, relations, boundaries. No graph writes

## Proposed monthly research record v1
Join monthly.csv by unique (site, month, vintage) to manifest.json by vintage for source URL, cell, timestamp, SHA256 and license. ERA5 UTC month starts inclusive, next month exclusive. SILO separate labelled month. Method #258 preregistered Type 7, baseline 1979–2014, threshold counts base_n/SILO_n. Require valid_days, T_C, P_mm, T90, P10, status, reason, eligible, joint_literal and joint. Empty numeric/boolean field means unknown. Interpret only test rows where eligible=True. Join summary.json by site and overall/season/month for denominators and overall year_interval. Gate RESEARCH_PENDING, Cooma NOT_ASSESSED. Reject altered hash, absent receipt, wrong grid, invalid month/unit, missing rights or unknown site. Regression test checks CSV key/flag invariants only. Full adapter intentionally absent.

Proposed view: two aligned anomalies from baseline calendar-month medians, joint marker on eligible dates, coverage strip, distinct missing and structural-zero labels. Toggle ERA5 and SILO rain only, disable temperature and joint layer for SILO. Toggle literal versus assessable flags with structural warning. Text alternative lists dates, counts, uncertainty and source. Distinguish reanalysis, interpolation and future observations. No forecasts or risk recommendations. ChatGPT science, provenance and licensing review then separate Founder release and staging/browser approval required.

## Actual record example
monthly.csv Dinner Plain, 2019-12, era1.json, 31 days, baseline n=36, T=15.629032 °C versus 15.106452, P=27.9 mm versus 50.0. Eligible hot/dry/joint true, status OK. Median departures +1.838710 °C and −69.3 mm. Summary annual-block range for the site 0–2.5%, one flag /120. SILO 26.5 mm versus 41.95, separate dry flag true. No daily timing inference.
