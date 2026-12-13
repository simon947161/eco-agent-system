# GTC-001 research package — corrected statistical release

Index for Issue #232 and PR #233. The prior family-wise p=.0667 is withdrawn; corrected code pairs every permutation statistic at its target lag.

- `BRIEF_ZH.md`: Chinese summary
- `INDEPENDENT_RECALC_EVIDENCE.md`: fresh remote retrieval and offline P0-A/P2 run evidence
- `GTC_TELECONNECTION_REPORT.md`: NASA POWER/MERRA2 corrected results
- `GPCP_REPLICATION.md`: NOAA PSL GPCP V2.3 cross-product replay
- `CROSS_PRODUCT_SENSITIVITY.md`: weighting/trend sensitivity
- `MAP_UPDATE_HOLD.md`: read-only map state and deployment gate
- `DATA_ADMISSION_REPORT.md`, `SOURCE_REGISTER.csv`, `EVIDENCE_MATRIX.csv`
- `RELATIONSHIP_MATRIX.csv`, `GLOBAL_TO_LOCAL_MODEL.md`, `LITERATURE_AND_REUSE.md`
- scripts: `gtc_teleconnection.py`, `gpcp_subset_reproduction.py`, `cross_product_sensitivity.py`

Replay only from this folder with standard library: `python gtc_teleconnection.py --offline`, `python gpcp_subset_reproduction.py --offline`, `python cross_product_sensitivity.py`. NASA POWER and GPCP point-grid responses are retained.
