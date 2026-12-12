# ClimateOS Earth Monitor 001

**Status:** bounded research package; six work packages documented, one lightweight ERA5 archive baseline computed. No deployment, model installation, new data download, or change to frozen HEAT-001.

This package extends the existing ClimateOS research thread. It is not a second monitoring service. Reuse targets are the Eco Engine, DESF, four-site water map, Relationship Explorer, existing snapshot integrity/restore work, and the earlier four-site research branches. All forecast scores below are explicitly an internal, short-window ERA5 reanalysis comparison, not observed weather skill.

## Index

- [Master plan](MASTER_RESEARCH_PLAN.md)
- [Data admission](DATA_ADMISSION_REPORT.md)
- [Four-site continuity audit](FOUR_SITE_CONTINUITY_AUDIT.md)
- [Global sources](SOURCE_REGISTRY.csv)
- [Scientific evidence matrix](SCIENTIFIC_EVIDENCE_MATRIX.csv)
- [ClimateOS relationship matrix](RELATIONSHIP_MATRIX.csv)
- [OGWD review](OGWD_ENSO_SCIENCE_REVIEW.md)
- [WorldMonitor review](WORLDMONITOR_ARCHITECTURE_REVIEW.md)
- [TSLib baseline report](TSLIB_BENCHMARK_REPORT.md)
- [License/security review](LICENSE_AND_SECURITY_REVIEW.md)
- [Architecture proposal](ARCHITECTURE_PROPOSAL.md)
- [Execution receipt](EXECUTION_RECEIPT.md)
- [中文简报](BRIEF_ZH.md)
- [ChatGPT handoff](HANDOFF_TO_CHATGPT.md)
- [Next session](NEXT_SESSION.md)

## Reproduction

Run `python benchmark_era5_baselines.py --input <path-to-existing-input.json.gz>` with Python standard library only. The archive is deliberately not copied into this PR; its immutable GitHub source is the `docs/research/four-site-drought/runs/2026-12-02/input.json.gz` file at data-branch commit `5e5389b15cf81742aaaf85856e393b122e75405c`, SHA-256 `dff62ac6fa7e088e5d5ea970479cf7a3aba92d696c29ba6c237f9c13c5cb8e62`. Archive metadata `as_of` is Dec 2; actual daily samples end Dec 1.

## Limitations

The 126-day sample is one short season and spatially sparse. ERA5-derived values are not independent observations; the seasonal tail has few cases; no confidence intervals or independent site/year holdout were computed. TSLib and AI models were not run. Scores cannot support a ClimateOS forecast product or claims of AI improvement.
