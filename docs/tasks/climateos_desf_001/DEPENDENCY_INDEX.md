# Existing research and one dependency map
2026-12-08 · Read-only reconciliation; fixed remote references in [repository_snapshot.json](evidence/repository_snapshot.json)

## Canonical reuse

| Workstream | Fixed current reference / actual path | Status and DESF use |
|---|---|---|
| Earth-system substrate #150 / PR152 | [cf91e4a… / docs/tasks/climateos_earth_system_coupling_lab_001/](https://github.com/simon947161/eco-agent-system/tree/cf91e4a061341bc33d16400bcf4c6a2c2817aa65/docs/tasks/climateos_earth_system_coupling_lab_001) | Synthetic State/Field/ModelPort baseline; scientific validation pending |
| Earth Relations #154 / PR155 | [a2863db… / docs/tasks/climateos_adaptive_earth_relations_runtime_001/](https://github.com/simon947161/eco-agent-system/tree/a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30/docs/tasks/climateos_adaptive_earth_relations_runtime_001) | Draft; current code/readme/tests/repair evidence reviewed. Reuse typed dependency/exchange contracts, not claim of causal discovery |
| Four-site #122 / PR203 | [86fc57d… / docs/research/four-site-drought/](https://github.com/simon947161/eco-agent-system/tree/86fc57dba0d6da357888932c2f7f2bbaa7ef6bb3/docs/research/four-site-drought) | P0 frozen Draft; model reanalysis distinguished from Windows model-current/forecasts |
| Four-site P1 / PR206 | [c710f0a… / docs/research/four-site-drought/p1/](https://github.com/simon947161/eco-agent-system/tree/c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8/docs/research/four-site-drought/p1) | Founder accepted bounded diagnostics, still Draft. Reuse SILO/day alignment, topology, gauge counterexamples and QA; no collector integration authorization |
| Daily published artifact | [be9448a… / live.json](https://github.com/simon947161/eco-agent-system/blob/be9448ab4d05e2a3eed40c0d5667e5b1dfbb7cb6/docs/research/four-site-drought/live.json) | Independent small input audit in this P0; source store unchanged |
| Hydrology / PR129 | [987cc1d… / hydrology_contract.py](https://github.com/simon947161/eco-agent-system/blob/987cc1dc7170204e5eab3d1750590ba463ea9d08/cczps_lite/qgis_local_spatial_foundation/hydrology_contract.py) and [execution state](https://github.com/simon947161/eco-agent-system/blob/987cc1dc7170204e5eab3d1750590ba463ea9d08/docs/tasks/climateos_regional_public_os_001/EXECUTION_STATE.json) | Draft; reuse CRS/version/source/QC gates. HRS410033 historical streamflow exists; rainfall-lineage, current authenticated access and numerical join gates remain blocked. No credential work |
| WHH #166/#167 / PR169 | [b143485… / docs/tasks/climateos_science_handoff_20261124_001/](https://github.com/simon947161/eco-agent-system/tree/b143485ed0db7af48ecd19aa7b93c5f234cede46/docs/tasks/climateos_science_handoff_20261124_001) | P0/P1 discovery, SCIENCE_PENDING/DATA_NOT_READY. COO300/outfall relative-direction conflict, full topology unverified; reuse transport/occurrence/exposure distinction |
| HEAT #173 / PR174 | [de0b951… / docs/tasks/climateos_heat_001/](https://github.com/simon947161/eco-agent-system/tree/de0b951e5644696e956c20cc03ab848e5742be70/docs/tasks/climateos_heat_001) | Draft source/dimensional audit; reuse boundary and double-counting logic |
| HEAT #188 / PR187 | [10f7395… / L2_REVISED_EXECUTION_CONTRACT_DRAFT.md](https://github.com/simon947161/eco-agent-system/blob/10f739581eb03d0cac71b6a1e35c182a8be4e7a1/docs/tasks/climateos_heat_001/l2_repair_p0/L2_REVISED_EXECUTION_CONTRACT_DRAFT.md) | DRAFT / NOT AUTHORIZED FOR COMPUTATION; keep solver, annual matrix and original caps frozen |
| HEAT #189 / PR190 | [8101d81… / site_heat_cold](https://github.com/simon947161/eco-agent-system/tree/8101d81be403ddaf45f7cbd9fe80081bf63baeb0/docs/tasks/climateos_heat_001/site_heat_cold) | Equal-service synthetic accounting; no ecological benefit validation |
| HEAT #189 / PR191 | [6bd7b64… / site_heat_cold](https://github.com/simon947161/eco-agent-system/tree/6bd7b640736ebe3d6dd0703bfa3dad04e9778e3d/docs/tasks/climateos_heat_001/site_heat_cold) | Spatial/transport and wastewater–methane interfaces; separate from actual causal site evidence |
| HEAT #192 / PR193 | [665a860… / evidence_pilot/](https://github.com/simon947161/eco-agent-system/tree/665a860224330bfde60de11c4fb02b64116008da/docs/tasks/climateos_heat_001/site_heat_cold/evidence_pilot) | Public industrial evidence + offline agent prototype; API online use not executed; tank/net-carbon effects DATA_NOT_READY |
| HEAT latest PR205 | [afe5716… / evidence_pilot/sixth/](https://github.com/simon947161/eco-agent-system/tree/afe571677626bc5c45c6621198b01d0261532d40/docs/tasks/climateos_heat_001/site_heat_cold/evidence_pilot/sixth) | Old Caz / Rinse Over Run, same-clock and measurement gaps retained. PR196/197/199/200/201/202 are predecessor evidence, not independent replications |
| HEAT public science #204 | [Issue #204](https://github.com/simon947161/eco-agent-system/issues/204) | Open, no ACK/comments at read time and no matching delivery PR found in inspected latest 100 PRs. PUBLIC_DELIVERY_NOT_VERIFIED; no website publication attempted |
| Earth science expedition #156 / PR157 | [48babfb… / docs/research/world-science-expedition/](https://github.com/simon947161/eco-agent-system/tree/48babfb8c9b1fb51539ec5bcc173ae037b1e69d6/docs/research/world-science-expedition) | Draft delivered beyond stale issue-body “unverified remote” status. Reuse BMI/NUOPC compatibility limitations; no new learning app |
| CarbonOS #131 / PR132 | [2ec66ae… / docs/research/carbonos/](https://github.com/simon947161/eco-agent-system/tree/2ec66ae41ae2e1d4a0f1aaa92aa98c9f0ff4c5b0/docs/research/carbonos) | D3 no admitted raw observations; reuse source/rights and evidence passport semantics; no emissions/credit inference |
| AWT PR163/165 | [75efe58… / docs/tasks/climateos_awt_001/p4/](https://github.com/simon947161/eco-agent-system/tree/75efe58b2443faf22446c6209216e0ef5cf56784/docs/tasks/climateos_awt_001/p4) | NO_SUITABLE_DATASET; frozen. Carbon accounting is distinct from soil ecology or heat attribution |
| AI-INFRA PR207 | [809a95b… / research/ai-infra-001/](https://github.com/simon947161/eco-agent-system/tree/809a95be6f0dbf41f24bec2886fcc2f92e8e6d54/research/ai-infra-001) | Research Draft; permits/capacity not actual heat-release measurements. Reuse thermal boundary caution |
| Trust PR209 | [76d87f8… / docs/research/web3-trust-001/](https://github.com/simon947161/eco-agent-system/tree/76d87f8c4a89881e3d3bf7101ff0f1d2d7f0c4e9/docs/research/web3-trust-001) | Draft; provenance/signatures do not prove physical truth. Reference, do not build a parallel evidence store |
| WaterOS | [main README at 9eb7577…](https://github.com/simon947161/eco-agent-system/blob/9eb7577e145e76161f9f1cd8509348b19c2904cc/README.md) plus Hydrology/WHH above | Named application direction in public main; distinct standalone current WaterOS engine NOT_FOUND in inspected trees. No guessed memory identifier |
| EcoEngine / CCZPS | [main principles](https://github.com/simon947161/eco-agent-system/blob/9eb7577e145e76161f9f1cd8509348b19c2904cc/docs/project-principles.md), PR152/155 public integration | One physical/evidence substrate, scoped adapters. Private historical algorithms and PR130 untouched |
| EB–001 Eastern Broadacre | NOT_FOUND in bounded public search | No exact canonical issue/path/SHA established; do not fabricate or create a competing initiative |
| Farming Forecaster / FeedWatch | S12 / S01 in sources.json | External candidate evidence/methods; not repository model implementations or licence grants |

## PR155 fixed baseline versus actual current HEAD

The #154 body still mentions historical `256f950685c0eafd3771ff1c1c8fe696de6f5d1d`; current PR HEAD is `a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30`. The shared parent baseline is PR152 `cf91e4a061341bc33d16400bcf4c6a2c2817aa65`. Later changes move checkpoint before rainfall synchronization, protect complete state/time rollback and calculate per-unit differences rather than treating an equality assertion as a measured zero error.

Read tests cover shared forks/joins, atomic coupled ports, conservation, nonconvergence and late exception rollback, lag/clock/units, forbidden context forcing, missing values and performance counterexamples. Archived receipt: 29 affected tests; 768 repository tests with one local Windows skip. Current historical CI run [42997663489](https://github.com/simon947161/eco-agent-system/actions/runs/42997663489) is completed/success at current HEAD. This P0 read its API status and archived test source/receipt; it did not rerun that suite or infer a fresh test count from CI metadata. [Evidence snapshot](evidence/repository_snapshot.json)

## Earlier Founder research located and limits

- [TTEG_METHOD.md at main base](https://github.com/simon947161/eco-agent-system/blob/9eb7577e145e76161f9f1cd8509348b19c2904cc/docs/02_GOVERNANCE_LAYER/TTEG_METHOD.md): thermal/temporal/environmental relationships, drought legacy, snowmelt timing, vegetation recovery and salinity. Its simplified R(t) is explicitly not a final scientific model. “Salinity accelerates under heat stress” needs water/salt/source/transport conditions; it is not a universal law.
- [ECOENGINE_RUNTIME_PHILOSOPHY_v0.1.md at base](https://github.com/simon947161/eco-agent-system/blob/9eb7577e145e76161f9f1cd8509348b19c2904cc/docs/ECOENGINE_RUNTIME_PHILOSOPHY_v0.1.md) and [possibility framework](https://github.com/simon947161/eco-agent-system/blob/9eb7577e145e76161f9f1cd8509348b19c2904cc/docs/02_GOVERNANCE_LAYER/POSSIBILITY_COMPUTING_FRAMEWORK.md): indexed references to soil degradation/salinity; treated as conceptual context, not validation.
- [2026-07-23 recalibration handoff](https://github.com/simon947161/eco-agent-system/blob/9eb7577e145e76161f9f1cd8509348b19c2904cc/docs/context-packets/2026-07-23_FOUNDER_VISION_RECALIBRATION_KARAMAY_COOMA_HANDOFF.md): public-record water timing, salinity and drought/flood coexistence concepts. Historical recollections remain unverified; personal details and remembered numerical claims are not reproduced in this package.
- [2026-11-11 expedition vision](https://github.com/simon947161/eco-agent-system/blob/48babfb8c9b1fb51539ec5bcc173ae037b1e69d6/docs/research/world-science-expedition/FOUNDER_VISION_AND_DIALOGUE_20261111_ZH.md): learning from mature science, distinguishing engineering and environmental understanding; text is AI synthesis, not automatically verbatim Founder speech.
- Earlier exact **moving ecological contour** research: NOT_FOUND in inspected main docs/research keyword search and selected relevant PR trees. #210 is the current confirmed mandate. Terrain contours are not ecological contours.

Search scope: remote main recursive tree (not truncated); most recent 100 all-state PR records; selected trees #129/132/157/169/174/203/206/207/209; main Git grep for contour, ecological threshold, moving boundary, salinity, soil degradation, EB-001/Eastern Broadacre and Chinese variants; GitHub issue search “Broadacre” returned only #210. NOT_FOUND is bounded to this scope, not proof no private/older/unindexed material exists. No private archive or personal correspondence search occurred.

## Dependency map and deduplication decision

~~~mermaid
flowchart TD
  A[Four-site P0/P1 and daily source branch] --> B[Source/time/QC admission]
  H[Hydrology PR129 and WHH PR169] --> B
  C[CarbonOS evidence and trust records] --> B
  B --> D[PR152 State Field ModelPort]
  D --> E[PR155 typed relations and atomic exchange]
  F[HEAT accounting and frozen constraints] --> E
  G[Earth science expedition interface lessons] --> D
  E --> I[DESF proposed diagnostics and falsification]
  I --> J[Human scientific review]
  J --> K[Separately approved future stages]
~~~

DESF owns this question and design, not the upstream data stores or frozen solvers. Keep one dependency index here, link exact prior work, and reconcile any future merge only under separate authority. This independent PR targets main and adds no upstream branch's code or data.
