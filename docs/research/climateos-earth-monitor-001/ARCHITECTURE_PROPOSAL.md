# Unified Environmental Computing System — proposal

## Flow

`scheduled source adapters → immutable raw snapshot + provenance manifest → admission/QC and unit normalization → typed ClimateOS Fields → validated derived products → Eco Engine / DESF / Relationship Explorer / four-square map`

Adapters remain separate by source because authentication, license, latency, revisions, and QC differ. A shared contract normalizes variable identity, units and geometry without erasing source semantics. Research views consume immutable versions; consumers never scrape another screen or infer freshness from file modification time.

## Operational contract

Each snapshot has `source/product/version`, `retrieved_at`, `issued_at`, `valid_time`, `representation`, `coverage/gaps`, `licence`, `QC`, `input_hash`, `schema_version`, and `freshness_state`. A publisher validates then atomically activates a manifest pointer. On failure it keeps last-good data and presents a stale badge, age and reason. Four-square displays distinct per-source freshness and must not imply a uniform cutoff.

## Scientific interfaces

Environmental products may supply later boundary conditions to heat/energy research after approved admission. Do not mix ERA5 reanalysis with archived forecast inputs or station truth. For heat-energy balance, keep radiative, sensible, latent, ground/storage and anthropogenic/industrial terms with unit and control-volume metadata. Global radiative forcing is W/m² over a global surface; local industrial or building heat may be W over a bounded facility. Convert only through an explicit area/time boundary and do not equate these scales. HEAT-001 remains frozen and synthetic; no weather-data injection is proposed in this package.

## Build sequence requiring future approval

1. Agree the four-site map canonical path, publication route and freshness semantics.
2. Approve one small source adapter and one end-to-end snapshot/manifest smoke check.
3. Add independent observations and archived issue-time forecast cases with licenses/QC.
4. Reproduce baselines and confidence intervals before a pinned model comparison.
5. Extend to typed OGWD/ENSO evidence records only after primary papers/data and the nonlinear target metric are specified.

This proposal reuses current ClimateOS interfaces; it is not authorization to implement a publisher or change a frozen model.
