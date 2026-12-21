# Unified ClimateOS Environmental Computing System

Data flow: source-specific adapters (BOM / GA GNSS / JAXA / ACCESS / DEM) → observation envelope and provenance → QC, unit and support checks → Eco Engine typed Field → DESF ModelPort coupling → Relationship Explorer evidence graph → four-site map read-only preview. Physics priors may feed an optional AI residual only after local validation. Uncertainty, lineage and status travel with each field.

Reuse ClimateOS Eco Engine and DESF Field, ModelPort, graph and ports documented in PR #211 and map/relationship records #217–#222. This package adds only an offline admission contract, not another platform or live collector. Proposed adapter shape: inspect_source() -> SourceDescriptor, read_window(request) -> typed Field, health() -> LIVE|DELAYED|STALE|OFFLINE|FALLBACK|RECOVERING|UNVERIFIED. No silent interpolation or source substitution.

Each field retains variable, canonical unit, UTC semantics, CRS, spatial/temporal support, source URL/product/version, licence, checksum/lineage, QC flags, uncertainty, evidence kind (OBSERVED_STATE, CONSTRAINED_ESTIMATE, SIMULATED_STATE, SYNTHETIC_TEST) and freshness. ERA5 is a constrained estimate, not a station observation. Missing data remains null.

1. Source adapter handles source format/auth only; it cannot relabel data or hide missingness.
2. Admission validates schema, UTC awareness, units, support, provenance and status. Domain conversion needs an explicit approved transform.
3. Physics computes only with sufficient inputs; records equation/version and propagated uncertainty.
4. Optional ML residual requires geography/time holdouts and an independently validated baseline. Vernier weights are not approved for Australia by this audit.
5. Eco Engine/DESF coupling uses existing typed states. No code in those production interfaces is changed here.
6. Relationship Explorer and map consume offline/read-only evidence. No production refresh, scheduler or staging state is touched.

Hardware gate: RTX 5060 8,151 MiB, ~2,555 MiB used at snapshot; Python 3.14.4, no PyTorch/CUDA compiler/WSL or scientific Python stack. RAM query denied; RAM unknown. Suitable for stdlib tests only, not model readiness. Vernier checkpoints ~1.0–1.1 GB and dataset/static inputs hundreds of GB; no weights/data downloaded and no inference/training run. Heavy compute deferred pending supported isolated stack, rights review and measured budget.
