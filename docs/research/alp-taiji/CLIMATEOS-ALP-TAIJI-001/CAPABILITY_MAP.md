# Reuse at 5b595995bd49403b403b420ef7e26fa664353e89
Track | Existing evidence | Gap and decision
---|---|---
Climate | cczps_lite/qgis_local_spatial_foundation/terrain_contract.py and hydrology_contract.py, tests/test_qgis_cooma_terrain_boundary_pack.py and tests/test_qgis_cooma_hydrology_pack.py | ADAPT terrain and catchment checks, no verified fine observations. WAIT upstream SR
Weather | [EcoEngine four-site history](https://github.com/simon947161/eco-agent-system/blob/c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8/docs/research/four-site-drought/p1/README.md) SILO vs ERA5 day boundaries | ADOPT simple comparison as research control only, WAIT calibrated forecasts
Fusion | cczps_lite/contracts/environmental_coupling_relation.schema.json requires evidence_sources, states, relations and boundaries. tests/test_environmental_coupling.py | ADAPT provenance, REJECT direct joins. No verified Possibility Computing adapter

Optional independent record per lane with source/model/version/hash, variable/unit, CRS/cell bounds/effective and nominal resolution, calendar, baseline, member or quantile ID, correction chain, QC/missing reason, uncertainty, validation and rights. Weather requires initialization UTC, lead and valid UTC plus archive availability cutoff. Climate requires epoch, GCM/RCM and SSP, excludes forecast timestamps. Compare approved summaries only in Monitor. Dryland Developer Explorer receives scenario-labelled ranges after human review. No regulatory, operational or water-balance input.
