# Actual P1 results and scientific limits
2026-12-08 · all values from [byte-preserved worker logs](evidence/run_logs.zip), summarized by [review_results.py](review_results.py)

## Result and provenance

**36/36 worker cases PASS; 51 targeted contract/negative controls PASS; 9 intended fault/rollback attempts PASS.** Unexpected failures and automatic reruns: 0. There were 840 retained physical steps, 3 additional steps committed then intentionally rolled back, and 23,520 native ModelPort proposal calls including rejected attempts. Proposal calls include fixed-point iterations; they are not independent experiments.

Registration commit `0a55fc1f2c13878e6338e8ee4512194931b737ed` was created at 2026-12-07 20:27:59 UTC, before run start 20:28:18.277115 UTC (2026-12-08 07:28:18 AEDT). Six registered file hashes stayed unchanged. All 12 actually imported runtime modules matched the fixed PR155 Git source map; the larger map contains 87 available Python blobs, not 87 executed modules.

## Conservation: measured, not assumed zero

| Quantity | Largest actual absolute residual | Registered ceiling |
|---|---:|---:|
| Native and independent per-step water | 3.725345769714505e-15 kg/m² | 1e-8 kg/m² |
| Native and independent per-step enthalpy | 5.99958411839907e-8 J/m² | 1e-5 J/m² |
| Cumulative area-mean water | 1.819100425848319e-13 kg/m² | 1e-7 kg/m² |
| Cumulative area-mean enthalpy | 2.0372681319713593e-6 J/m² | 1e-3 J/m² |

Per-cell signed residuals and step ledgers remain in every physical-case stdout. The independent ledger reconstructs state differences and the two-half-step boundary relaxation/ventilation rather than assuming a returned “PASS” is a numerical residual. Its inputs still share the declared equations and exchange values with the model: this is numerical verification, not independent environmental measurement.

The original native ledger also checks lateral-boundary closure. Spatial diffusion is tested in S04; nonlinear exchange is isolated in S10. These tests do not prove the behaviour of every combination of nonlinear exchange and lateral diffusion.

## Analytic and baseline cases

- S01: exact unchanged state and persistence both give zero error; complexity provides no benefit.
- S02: at 100 s, W=50.2 kg/m² and Ts=298.005 K. Maximum observed errors across resolutions are 1.8474e-13 kg/m² and 1.0232e-12 K. The point balance is already exact; persistence misses .2 kg/m² and .005 K.
- S03: final W=150 kg/m² and cumulative runoff=.5 kg/m², both exact in these runs. This is capacity overflow in an idealised slab, not simulated inundation or a flood-risk result.
- S04: compare finite-volume heat diffusion with an independent continuous cosine solution averaged over cells:

| Cells | dx m | dt s | Model L∞ error K | No-transport point-balance error K |
|---:|---:|---:|---:|---:|
| 4 | 100 | 25 | 0.0010966127406959458 | 0.022146040512723175 |
| 8 | 50 | 6.25 | 0.0003010463195778357 | 0.023970701518351234 |
| 16 | 25 | 1.5625 | 0.00007701247011482337 | 0.02444031532417057 |

Refinement error ratios 3.642671 and 3.909059 exceed the registered 3.2. The reference is a manufactured diffusion problem and dt decreases with dx²; this supports convergence of this combined discretization, not a separately isolated temporal-order estimate. Its advantage over no transport follows from including the process deliberately present in the analytic target, not a measured gain in ecological prediction.

## Contours, topology and uncertainty

S05's water root moves from 200 to 190 m in 100 s. Root error was 0 in the recorded floating-point results; local diagnostic speed was −.1 m/s (one result differs by about 2e-17). A declared common ±.2 kg/m² water bound yields [188,192] m. This is a deterministic input bound, not a calibrated confidence interval. The exact point-balance baseline already produces the same root; **no incremental benefit from contour representation is established**.

S06's strict positive threshold region changes from 1 to 2 components; S07 reverses 2→1. The analytic quadratic roots are 129.28932188134524 and 270.71067811865476 m. S06 root errors for 4/8/16 cells are 12.377344785326159 / 4.0440114519520876 / 1.2662336743075855 m. All are within the declared dx/2 bound, but the coarse line is visibly approximate in numerical terms. S08 passes through a flat-on-level event at 50 s and ends with an empty positive region. S09 returns a plateau and NOT_IDENTIFIABLE speed.

These are one-dimensional threshold-region events over cell-centre support, extruded over a uniform strip. They do not demonstrate arbitrary two-dimensional ecological contour topology, resolve subcell features, or justify extrapolating to the domain boundary. An all-positive field has no threshold crossing yet is not an empty positive region; both properties are recorded separately.

S12 remaps pairs of equal-area cells using the existing covariance logic: independent unit sigma becomes 0.7071067811865476; fully correlated unit sigma remains 1; unknown sigma remains null. Maximum difference from these analytic linear cases is 0. Missing/nonfinite samples and unordered coordinates are rejected. This is not a nonlinear uncertainty-propagation or calibration study.

## Actual nonlinear exchange and rollback

S10 n=16 uses original two-way Surface/Atmosphere ModelPorts. Area-mean final changes over 100 s are:
water −0.0011057659321433988 kg/m²; surface temperature +0.0004932768944563293 K; air temperature +0.01192365161789155 K; specific humidity +2.647565287432587e-5 kg/kg. All exchange and boundary ledgers close within the limits above. Coefficients and storage capacities are assumed; no analytic exact trajectory or ecological realism is claimed for S10.

S11 checks units, clocks, spatial support and synthetic-as-observed rejection. At each resolution the expected nonconvergence and late-air exceptions preserve the native coupler's state/clock checkpoint; an outer transaction also restores forcing metadata, revision and clocks, including after a real coupled commit. All nine before/after state hashes and clock arrays match. Intended rejection codes are preserved, not silently removed. Telemetry counters record attempted work and are not rolled back.

S12's graph controls reject unsupported units/clocks/support, statistical-to-physical promotion and a missing physical ledger. The graph supplies the existing physical dependency plan; contour calculations are explicitly post-step diagnostics, not newly registered causal graph operations.

## Scientific interpretation and remaining gates

**Observation:** all declared synthetic checks passed under bounded resources.
**Interpretation:** the reused contracts and this narrow runner are suitable for review as a reproducible numerical testbed.
**Unvalidated assumptions:** coefficients, slab support, chosen water/temperature thresholds, native ecosystem response, actual transport topology and observational error structure.
**Prediction:** none issued; forecast skill remains null.
**Recommendation:** independently review the fixed code/evidence and the null result against the exact point balance before considering any separately authorized P2.

No salinity, biodiversity, carbon loss, drought grade or ecological health has been validated. No real-site data were admitted, no site interventions recommended, and no old frozen gate was lifted. Synthetic checks cannot replace observation independence, spatial/temporal holdouts or prospective validation.
