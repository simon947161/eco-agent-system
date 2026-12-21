# Reuse architecture and proposed state/flux contract
2026-12-08 · DESIGN_ONLY · no engine, adapter or catalogue modification

## 1. Existing executable substrate and real limits

Reuse the fixed [PR155 graph](https://github.com/simon947161/eco-agent-system/blob/a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30/cczps_lite/integration/earth_relations/graph.py), [state.py](https://github.com/simon947161/eco-agent-system/blob/a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30/cczps_lite/integration/earth_system_coupling/state.py), and [ports.py](https://github.com/simon947161/eco-agent-system/blob/a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30/cczps_lite/integration/earth_system_coupling/ports.py).

- Field already holds units, grid/time support, kind, source/version/hash, licence, QC, uncertainty and lineage. Observed-state replacement is guarded. State checkpoint/reset and support matching provide the appropriate authority.
- Existing kinds: OBSERVED_STATE, CONSTRAINED_ESTIMATE, SIMULATED_STATE, HYPOTHESIS_SCENARIO. Reanalysis belongs to a constrained estimate, not automatically observed state.
- Grid supports only 1–16 cells; area geometry requires LOCAL_CARTESIAN_METRES. Vertical support is metadata, not a general 3D soil solver. Only restricted transformations/remapping are implemented.
- Existing rain/evap/runoff use kg m−2 s−1; rain_amount/water use kg m−2; temperatures K; pressure Pa; wind m s−1. Unit conversion is not licensed by changing a label.
- ModelPort exposes initialize/step/inspect/checkpoint/reset/evidence and declared field requirements. A step may return an uncommitted proposal. The coupler owns atomic water/energy acceptance.
- Five edge classes: PHYSICAL_FLUX, DECLARED_PROCESS_DEPENDENCY, STATISTICAL_ASSOCIATION, HYPOTHESIS_CANDIDATE, DIAGNOSTIC_DERIVATION. Statistical/candidate edges are context-only; OBSERVATION node kind is reserved without a generic observation loader.
- Graph is bounded at 256 nodes/1024 edges; only declared atomic feedback is allowed. Shared upstream nodes execute once per relevant clock. Graph linear traversal does not make an iterative physical solver linear-cost.
- Current graph conversion is identity-only. New units, depth layers, soil/ecology quantities, lateral routing and field-specific contour operators require future reviewed extensions. No claim that they already execute.

Static comparison found state.py and ports.py byte-identical to PR152 baseline; models.py differs by an optional `mapper` proposal hook in `advance`. Current versus historical graph source hashes were checked separately. [Actual audit](evidence/reuse_audit.json)

## 2. One pipeline, retained source ownership

~~~mermaid
flowchart LR
  A[Existing source registers and fixed snapshots] --> B[Admission: rights, source class, space, time, QC]
  B --> C[Existing Field and State]
  C --> D[Existing ModelPort proposal interfaces]
  D --> E[Typed graph and atomic coupled factors]
  E --> F[Conservation and uncertainty evidence]
  F --> G[Candidate diagnostics and contours]
  G --> H[Held-out validation and falsification]
  H --> I[Evidence Passport and human review]
  O[ENSO IOD SAM context] -. statistical context only .-> E
  T[Verified directed river topology] -. future routing adapter .-> E
  I --> J[Future decision support if approved]
~~~

The graph is a dependency/execution mechanism, not proof of causal identification. Keep raw observations and provider licences in their existing stores; the proposed DESF layer references them. Do not clone CarbonOS, WaterOS, HEAT or the four-site collector into a second platform.

## 3. Measurement schema to map into the existing contract

The [machine-readable design vocabulary](state_flux_contract.json) is a proposal, not a claim of compatibility with the current fixed CATALOG.

| Family | Variables / canonical units | Role and support |
|---|---|---|
| Water state | layer θ (m³/m³), water stock (kg/m²), snow water equivalent (kg/m²), water-table elevation (m with vertical datum), reach storage (m³) | Depth/cell/reach-specific instantaneous or interval mean; distinguish observed, derived and simulated |
| Thermal state | soil/air/water temperature (K), layer heat stock (J/m²) | Heat stock requires heat capacity, phase and control volume; air temperature is not total system heat |
| Soil/ecology state | EC (dS/m at stated temperature/extraction), SOC stock (kg C/m² and depth), biomass (kg dry matter/m²), biodiversity/function endpoint | EC is a proxy, not a conserved salt stock; species, rooting, phenology and reference ecosystem required |
| Water flux | precipitation, ET, infiltration, drainage (kg/m²/s); routed discharge (m³/s); irrigation/abstraction | Integration interval, sign, receiving compartment and transfer ID required; actual ET distinct from PET/ET0 |
| Energy flux | shortwave/net radiation, sensible/latent/ground/advection/anthropogenic heat (W/m²) | Net versus gross, incoming/outgoing sign and boundary defined; latent heat = Lv × mass flux |
| Context | terrain/soil texture, land cover/use, irrigation/fire/industrial disturbance, management histories | Categorical or versioned covariate, not an exchange flux |
| Gradient | ∇θ (m−1), ∇T (K/m), hydraulic-head gradient (dimensionless) | Common coordinate/vertical datum, scale and derivative uncertainty; inferred from field support |
| Diagnostic | SPI/SPEI/MCI, P/PET, stress probability, Γk and boundary displacement | Unitless except movement/distance; versioned reference/calibration; does not move mass or energy |

Each record needs: variable ID and semantic definition; value/null and unit; geometry/CRS/area/depth/datum; time start/end, calendar and observing day; source class; dataset/version/retrieval time/input hash; provider rights; QC flags and missingness reason; uncertainty/covariance or UNKNOWN; lineage; validation state; boundary and sign where applicable. Forecasts additionally need issue time, lead time, valid interval and model/version. A current estimate without these fields is not an archived skill pair.

## 4. Conservation and boundary definitions

For a land control volume including interception, snow, soil and groundwater, use mass per area and seconds:

`ΔS/Δt = P + I + lateral_in − ET_actual − lateral_out − abstraction`.

Infiltration, percolation and snowmelt are internal transfers when both compartments are inside this boundary. In a soil-only ledger they are explicit inputs/outputs. Do not count them both ways. For an area A and density ρ, route mass flux f to volumetric Q with `Q=f*A/ρ`; a point rain measurement requires representativeness/areal estimation before that operation. 1 kg/m² of water equals 1 mm equivalent depth; this does not convert PET into actual depletion.

For a surface control volume:
`ΔU/Δt = Rn + Qanth + Qadv_net − H − Lv*ET_actual − G`.
All terms are W/m² and use the same support. If soil is included in U, surface-to-soil G becomes internal rather than an additional loss. Water/energy advection and phase changes must be included or explicitly neglected with validity bounds. A proposed initial synthetic P1 may assume closed lateral boundaries only if this is labelled; a real routed catchment cannot inherit that simplification.

At each reach: `dV/dt = ΣQupstream + Qlocal + Qin_ground − Qdownstream − Qabstraction ± other_declared`. Travel time and storage need validated routing parameters. Static river topology is necessary but insufficient for active connectivity, inundation or pollutant transport. Dry pools, losses, reservoirs and reversals require conditional edges.

Salt-mass balance and carbon-stock balance are separate ledgers. Conductivity cannot be inserted as salt mass without chemistry/calibration; greenness cannot stand in for carbon sequestration. Store paired internal transfer IDs with opposite signs; reconcile globally before accepting a coupled step. Conservation is necessary, not empirical proof.

## 5. Proposed contour semantics and rejection

A contour object references field versions, R definition, reference ecosystem, k, uncertainty method, calendar/season, geometry support and extraction resolution. R may have multiple components. Use confidence regions or exceedance probability, not a falsely exact moving line. Include empty/disconnected contours and split/merge events. Hysteresis uses distinct entry/exit conditions and duration; retain history rather than resetting status from one day.

The normal speed relation `vn = −(∂R/∂t)/|∇R|` is a local diagnostic only where R is differentiable and its gradient is nonzero. Near a flat gradient, sparse data or a topology change, speed is NOT_IDENTIFIABLE; do not divide by a small noisy number. Motion need not equal water velocity.

Reject admission if rights are unknown, units conflict, observation days differ without an explicit adapter, point/area support is silently replaced, source dates leak beyond issue time, flow direction is inferred from site order, statistical context enters as physical forcing, or missing values are filled with zero. Future implementation should reuse current rejection and rollback evidence, with new adapters reviewed independently.
