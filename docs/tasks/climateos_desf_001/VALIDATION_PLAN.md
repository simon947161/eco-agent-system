# Validation, falsification, staged budgets and approval gates
2026-12-08 · Proposed future work only · P1/P2/P3/P4 NOT AUTHORIZED by #210

## Four different tests of progress

| Stage of knowledge | Question | Evidence that would count |
|---|---|---|
| Identification | Which state/parameter/relationship is observable or identifiable? | Measurement model, support and ambiguity; distinguish several parameter sets fitting the same data |
| Numerical verification | Does the code solve the declared equations/contracts correctly? | Analytic limits, convergence, conservation, rollback, unit/clock tests; no site-performance inference |
| Empirical validation | Do outputs agree with independent observations in the intended domain? | Frozen held-out observations, measurement uncertainty, event/site coverage and failure cases |
| Forecast skill | Does a prediction improve over available alternatives at a stated lead? | Immutable issue-time archive, operational latency, proper scores, uncertainty and baseline comparisons |

PR155/PR206 engineering acceptance is not a substitute for the latter two stages. DESF P0 does not change any existing SCIENCE_PENDING, DATA_NOT_READY or computation gate.

## Pre-register before looking at held-out outcomes

Choose a narrow endpoint first: for example a specified vegetation type's sustained root-zone stress onset/recovery, or a specified reach's high-flow event response. Flood inundation is a separate endpoint requiring stage/terrain/extent validation. Retain candidate Cooma separately; Auburn/Albury ambiguity remains unresolved. Four representative points are not a spatial training grid.

1. Freeze admitted source versions, coordinates, observation-day conventions, full years/events, management interventions and independently observed target labels. Root stress requires depth/species definition. Do not train and validate on two derivatives of the same ERA5 state.
2. Use blocked chronological training/validation/test periods; reserve a final untouched contiguous time block. For monthly 30-month rainfall features, set a purge/embargo at least as long as the maximum feature/label overlap (30 months plus outcome horizon where applicable). Choose event-block separation for short-duration physics. Record the data lost to purging.
3. Use leave-one-catchment or spatial-block holdouts with buffers exceeding an estimated correlation range; four named points alone cannot establish transferability. Keep an entire shared storm/event system in one fold; upstream/downstream sites are not independent replicates.
4. Fit scaling, climatology, missing-data treatment, PET choices, thresholds and feature selection using training data only. Overlapping rolling windows reduce effective sample size. Evaluate a second reference period as a sensitivity analysis, never tune to the final test.
5. Make persistence, seasonal climatology, rainfall-only percentile and SPI baseline mandatory. Add SPEI/physics balances, then a small regularised model; add gradient/connectivity/lag features in a final ablation. Keep input availability identical and tune complexity inside training folds.
6. If event counts do not support stable intervals, return INSUFFICIENT_EFFECTIVE_SAMPLE. Do not invent a universal minimum-n guarantee. Before execution, agree a precision/power target and practical improvement margin with a scientific reviewer.

## Metrics and null tests

| Endpoint | Primary metrics | Controls and falsification |
|---|---|---|
| Continuous soil water/temperature/flow | MAE and bias in native units; RMSE if extreme errors matter; mass/energy residual reported separately | Compare to persistence and simple balance, stratify depth/site/season; do not average incompatible units |
| Onset/end/recovery | Absolute onset and end-date error, duration/recovery error, missed/false alarms and warning lead | Freeze duration rules; score right-censored episodes and “no event” explicitly |
| Probabilities | Brier score and reliability; CRPS for distributions; interval coverage and width | Time-block bootstrap and catchment resampling where sample supports them; no confidence interval from nominal daily count alone |
| Flood response/inundation | Peak timing/magnitude and event volume for flow; depth/extent skill only with appropriate independent data | Alternative gauges and event boundaries; avoid equating daily mean peak with flood crest |
| Contour increment | Difference in held-out score/utility with and without contours; boundary-distance uncertainty where observations resolve it | Equal support/complexity point model; perturbed thresholds/resolution; no synthetic “truth” as real validation |
| Ecological response | Reference-community condition, habitat/soil-function and species-specific recovery alongside vegetation indices | Native dryland negative control; green but salinised/irrigated site; seasonal dormancy |

Negative controls: lagged predictors shifted beyond plausible causal windows; shuffled context within season with blocked permutations; disconnected catchment topology; same model values labelled as independent “observations”; duplicate records; future revisions incorrectly made available early. A performance gain that disappears under leakage removal, gauge substitution or reference-state stratification is a failed hypothesis, not a reason to remove that counterexample.

Confounders to measure or explicitly retain: shared weather systems, reservoir releases, abstraction/irrigation, land-cover change, fire, grazing, planting/harvest, instrument changes, source-grid/elevation errors and changing climate. Causal claims require additional identification assumptions; predictive ablation does not prove mechanism.

## Intervention research (P4 only after separate approval)

Candidate hypotheses include infiltration/soil-cover restoration, altered water timing, riparian protection, and reuse of industrial heat at suitable temperature and timing. Each needs a pre-intervention baseline, matched control or credible counterfactual, same service/production boundary when relevant, and enough pre/post seasons to assess recovery. Use BACI or randomisation where feasible; otherwise document the causal assumptions and sensitivity to unmeasured confounding.

Measure water balance and downstream availability, soil salinity, energy use and thermal receivers, lifecycle carbon, biodiversity/native reference response and displacement/rebound. A local benefit with downstream harm or a change explained by rainfall/management is not accepted as net success. Do not recommend operational irrigation, drainage, afforestation, mining rehabilitation design or equipment changes from P0.

## Staged resource proposals

These are ceilings for future requests, not spending authority or guaranteed runtimes. Any new spending still needs explicit approval; existing subscription does not authorize a metered model API.

| Gate | Proposed bounded work | Proposed ceiling and stop | Required approval/evidence |
|---|---|---|---|
| P0 now | Public read-only audit, small metadata/arithmetic checks and documentation | A$0 incremental, half-day envelope; no physical model/collector job | #210 RELEASE; stop at this Draft delivery |
| P1 synthetic | Extend existing contracts only after design review; ≤16 cells, ≤12 scenarios ×3 resolutions, no real-site inference | Local CPU only, ≤10 min total /60 s per case, ≤1 GiB working set, ≤25 MiB new output; stop on failed conservation/rollback or any cap | Founder approves exact scope, version and safety margins; retain #187 frozen |
| P2 historical | One endpoint, ≤4 initial sites plus justified spatial validation blocks; first reuse frozen data; request a precise small subset if needed | Proposed ≤30 CPU min, ≤2 GiB memory, ≤100 MiB newly acquired data, ≤50 MiB derived evidence, A$0; stop on rights/QC/independence or sample failure | Named URLs/versions/licences/size, temporal split and precision target approved before download/run |
| P3 prospective | Passive issue-time forecasts for a predeclared 90-day feasibility window; extend only for needed event coverage | Proposed ≤60 s/day local CPU, ≤5 MiB/day new input and ≤100 MiB retained evidence; no alerts/controls | Separate schedule/host authorization, independent verification stream, latency and stopping plan |
| P4 intervention | First an experiment/ethics/site-permission design, no field action | P4 design ceiling proposed 1 review day, A$0; field and compute budgets UNSET, no work starts | Professional/site/ecological review, credible counterfactual and downstream stop criteria; explicit Founder release |

A P1 synthetic pass does not admit real data; P2 historical fit does not prove prospective skill; P3 skill does not authorize intervention. Host-resource checks, if later required, belong to that future authorization and do not reopen Windows recovery now.

## Next approval decisions, in priority order

1. Review this P0 package and choose whether to authorize the small synthetic contract/contour falsification plan. No automatic transition.
2. Select one response and reference ecosystem; confirm candidate sites and whether a future target is point stress, streamflow or spatial ecological transition.
3. Authorize targeted missing evidence only after MCI coefficients, FeedWatch method access, independent soil/flow labels, topology and rights have concrete plans. No subscription purchase or external outreach is implied.
