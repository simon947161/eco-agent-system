# CRP research record — A/B

Question: Can Vernier, GA GNSS meteorology and existing environmental interfaces be combined as typed ClimateOS evidence without changing HEAT-001 or overstating observations?

Findings:
- Vernier is an HRRR-domain near-surface temperature/dewpoint/wind pipeline with physics and learned residual components. Australian skill is unverified; weights were not run.
- GA publishes RINEX/COST documentation and Ginan software. This host could not resolve the data endpoint; no ZTD was acquired, PWV computed, or rain lead-skill experiment run.
- JAXA status reports EORC suspensions; Earth API/G-Portal are alternatives but no product sample was read.
- Existing ClimateOS records support typed evidence, model ports and read-only map relationships. The new stdlib admission gate runs with synthetic fixtures.

Reproducibility: python -m unittest -v test_observation_contract.py. No real environmental observations or satellite pixels bundled. This is documentation review plus structural contract verification, not scientific validation. No causal or prediction claim is established.

Recommendation: keep sources RESEARCH_ONLY, GA sample BLOCKED_SAMPLE; none VERIFIED_CONNECTED. Later work needs sample access, licence/QC review and independent time/site holdout. HEAT remains read-only.
