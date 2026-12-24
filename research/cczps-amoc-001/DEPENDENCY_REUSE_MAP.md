# Read-only dependencies

Base 5b595995bd49403b403b420ef7e26fa664353e89. AGENTS.md embedded AREP 01–14 matches Git blob d3333968a4880800306a013fc0b79af9232aa030 (body with single trailing LF), verified in simon947161/Simon ai-governance/AGENTS.md tree f701c5cfa1ad4490f172e11651b63a12dd751239. README, roadmap, contribution and project principles reviewed for scope. Taskbook architecture, atlas and Lite file hashes matched the three specified blobs. Keep physical response separate from judgement and review.

| Issue / PR | Immutable commit | Use |
|---|---|---|
| #150 / #152 | cf91e4a061341bc33d16400bcf4c6a2c2817aa65 | cczps_lite/integration/earth_system_coupling/state.py need, Rejection, covariance_check, canonical and digest run on observations and evidence. tests/test_earth_system_coupling.py informed rejection cases. Field catalog has physical units and spatial grids. Inventing a site/time for dimensionless state would mislabel it. |
| #153 | fcea1629d345596cb4094a1a6686d5e6750c2304 | experiments.sweep calls fixed simulate and strategies. Its weather ModelPort and paired cases cannot run these RHS functions directly. Preserve bounded sweep, explicit incompatibility and paired comparisons. |
| #154 / #155 | a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30 | earth_relations/graph.py typed edges reviewed. No admitted physical edge to sites. |
| #210 / #212 | 10e08fa842e00b73baaeafb5090da5ddae505caf | docs/tasks/climateos_desf_001/p1/experiment.py require and contours executed for ordered finite shock axes. roots_m values reinterpreted only as interpolated dimensionless sign crossings, never geographic lengths. Validation and ledger patterns informed independent checks. |
| #216 / #217 | a4c360f9b5a2699f7739b8dacc44983df9e07f5b | docs/research/relationship-explorer/RESEARCH_INDEX.md and engine test evidence inspected. Index-only, no staging or UI integration. |

reuse.py selects named definitions from pinned Git objects, no branch checkout. Main cczps_lite/engine/scenario_compare.py imports domain-specific forcing and adaptation. Its evidence_layer.derive_evidence_strength is called directly with concept study / low. Comparison adapter uses paired unitless losses, with separate source and uncertainty records here. No changes to EcoEngine, DESF, collector or frozen heads.
