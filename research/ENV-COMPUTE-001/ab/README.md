# ENV-COMPUTE-001 A/B — isolated evidence prototype

Research date: 2026-12-12 (Australia/Sydney). Base main: 9eb7577e145e76161f9f1cd8509348b19c2904cc.

This is an offline, standard-library-only metadata admission gate and evidence dossier for VERNIER-AU-001 and ATM-WATER-001. It does not fetch or transform observations, train/infer a model, alter the production map, or edit HEAT-001. No real observation sample was acquired. Test records are explicitly SYNTHETIC_TEST and cannot be marked LIVE.

Files: observation_contract.py (deterministic metadata/QC gate plus explicitly parameterized ZHD/PWV formula helpers); test_observation_contract.py (eight offline tests); evidence_matrix.md; architecture.md; founder_brief_zh.md; resource_ledger.md; CRP.md; HANDOFF_TO_CHATGPT.md; execution_receipt.md.

Run: python -m unittest -v test_observation_contract.py

PASS means only that the metadata gate handles specified synthetic and malformed cases. It does not certify a scientific product adapter or data accuracy.

VERNIER-AU-001: PARTIAL / RESEARCH_ONLY; Australian operational inference not established.
ATM-WATER-001: PARTIAL / BLOCKED_SAMPLE; official product documentation inspected, no traceable live ZTD sample or station-level LIVE status verified.
