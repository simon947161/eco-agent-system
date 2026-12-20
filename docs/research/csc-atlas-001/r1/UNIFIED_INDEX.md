# CSC-ATLAS-001 R1 · CRP · 2026-12-16

Begin with [舒民简报](FOUNDER_BRIEF_ZH.md) and [three models](RELATIONSHIP_MODELS_ZH.md). The key result is that a lower peak can coexist with more electricity and that heat rejection choices trade water for power. The goal is to test whether benefits and local burdens fall in different places. The current evidence cannot locate all beneficiaries. Keep scenarios separate from observations and decline country rankings. Next request matched, authorised meter and service records and repeat browser validation before publication.

- W0 · SOURCE_INDEX_R1.json, evidence.json, demand_checks.json, evidence/R0_inputs.sha256. Unmodified claim_registry.json and source snapshot one directory above.
- W1–3 · assumptions.json, models.py, W1.json, W2.json, W3.json. Each output contains reference cases, sensitivities, contextual IDs and input hashes. Run python models.py then python test_models.py using Python 3.10+ from this folder.
- W4 · network.py, roles.json, NON_AU_SUPPLY_DEMAND.json and .csv. Null in JSON corresponds to blank CSV. PASS marks plausible tests. UNKNOWN and FAIL stay off the map.
- W5 · MODEL_INTEGRATION.md, test_upstream.cjs, ../adapter.js, build.py, ui.js, compare.txt, zh.txt, OFFLINE.md. Run python build.py to regenerate the network and ZIP. Extract to OUT, run node test_ui.cjs OUT for mock checks and python test_globe.py only on a machine with existing Playwright, Node and Chromium. No browser is required for models. Use sha256sum -c SHA256SUMS.txt before re-running tests that refresh receipts.
- Delivery · CSC-ATLAS-001_Globe_Bilingual.zip, MUSE_PUBLICATION_ZH_EN.md, EXECUTION_RECEIPT_R1.md, SHA256SUMS.txt. Original R0 archive and manifest are untouched. No publication authorised.

Keywords: ClimateOS, Relationship Explorer, HEAT-001, CarbonOS, BuildingOS, WaterOS, AI-WATER, EARTH-MONITOR, GTC, CSC, 105/106, #240, #241.
