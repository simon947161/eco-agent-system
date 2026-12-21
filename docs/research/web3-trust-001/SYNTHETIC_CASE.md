# GEGG-VERIFIED-SERVICE-001 bounded service evidence package

## What was read and verified

PR179 fixed `5a2039a2753142b2eb17665da2dba6c4a8648b14`: public P1 passport and archived energy/exergy/carbon ledger. The copied ledger's SHA-256 is checked against the passport: `7fecb9a2e5d94dee1b173fffebecffd417cbd5ca418102ecf478058dfa888c04`. Content fetched through GitHub text API is retained with its final LF to match the declared digest. This verifies archived-byte linkage, not independently rerun physics. The passport itself records FOUNDER_ACCEPTANCE_PENDING; PR187 later calls P1 accepted/frozen. We preserve this difference as chronology, do not rewrite either record. P1 is SYNTHETIC, not a measured industrial facility.

PR187 `10f739581eb03d0cac71b6a1e35c182a8be4e7a1` remains DRAFT / NOT AUTHORIZED FOR COMPUTATION. L2 remains INCONCLUSIVE / MODEL_NOT_READY_FOR_RANKING. #204 is an Issue, not a PR; its public cold-store calculator task supplies a pedagogical formula lead. This task reads it, does not execute #204's separate website/publication mandate. No HEAT solver, fixture, contract, threshold or annual matrix changed or executed.

## Map existing outputs into service fields

| Package field | Existing HEAT source at fixed PR179 | Current intake / limitation |
|---|---|---|
| Inputs and timebase | P1_SYNTHETIC_INPUTS.json digest; passport hours_per_arm; ledger clock | Hash pointer only; no factory meter data or regenerated annual inputs |
| Boundary and units | ledger edge_ports; annual_edges_kWh; annual_exergy_kWh_ex | Preserve heat/electricity/fuel/exergy separately; no conversion into credits |
| Model version | passport.version / ledger.formula_version | HEAT-P1/1.0.0; byte-provenance copy, not current L2 validation |
| Result | cases.central.arms.*.annual_metrics / annual_residual_kWh | Archived synthetic values only; no customer savings or layout ranking inferred |
| Numerical uncertainty | hourly_max_abs_residual_kWh and published tolerances | Balance residual is not total model/measurement uncertainty; real uncertainty UNKNOWN |
| Review | passport.review; PR187 frozen status | Preserve chronology and review limits; qualified engineering sign-off absent |
| Provenance | fixed commit and original digest | Traceable, immutable link; source authenticity depends on repository trust |
| Signer/verification | No production professional signing identity in inspected P1 passport | This package uses public test-vector signers only, not the Founder/engineer identity |

## New executed pedagogical package

Use public/synthetic one-hour steady state: cooling100kW, COP3, recovery fraction0.6. Equations W=Qcool/COP, Qreject=Qcool+W, Qrecover=Qreject×fraction. Results: compressor33.333333333kWh, rejected133.333333333kWh, recoverable80.000000000kWh, remainder53.333333333kWh. Native doubles are used for this arithmetic; signed result fields are decimal strings because the research serialization rejects floats. Decimal display is not measurement precision. COP fixed; no auxiliary/transport/storage loss, seasonal mismatch, tariff, displacement or receptor response. 80kWh recoverable is not avoided energy or carbon benefit.

Signature/log verification authenticates the package bytes under explicitly public synthetic keys. A fresh rerun generates the same payload/checkpoint; no network calls or blockchain transactions. Native Node Ed25519 is checked against a public RFC8032 known-answer vector; no new cryptographic primitive, wallet or production key is created. The two synthetic keys are globally known and must never secure data.

## Minimum viable service proposal and counterexample

Proposed service: bounded industrial energy evidence-readiness assessment: meter/diagram/operating-time intake, boundary/units/time audit, comparable-service counterfactual, missing-data and uncertainty register, reviewable energy ledger and signed evidence handoff. Delivery is a review package, not a guaranteed saving, engineering design, carbon asset or compliance certificate. Real-site measurement, controls, temperature grade, safety, maintenance and independent qualified review precede any engineering claim. Customer willingness to pay, channels, liability and procurement fit are UNVERIFIED.

Counterexample (hypothesis/arithmetic, not test data): if 80kWh recoverable displaces zero useful heating in summer, its avoided energy is0. If pumping/temperature lift require10additionalkWh, net external-energy saving can be−10kWh. Heat relocation can worsen receiver exposure even if one meter improves. Comparable service and seasonal/time alignment must therefore precede benefit claims; recovering heat is not removing it from the planet.

## Incremental cost assumptions, not prices

| Work | Assumed effort/cost | Decision relevance |
|---|---|---|
| This offline demo | Existing Node/Python, no purchased service, no gas transactions | Incremental paid-service spend0; labour/electricity not measured |
| First evidence-readiness package | Analyst12–24h + independent engineer4–8h; illustrative blended AUD120–220/h | 16–32h × rate = AUD1,920–7,040 internal effort scenario; no quote, market price or willingness-to-pay evidence |
| Signed local handoff | Additional2–4h initial template integration +1–2h review/key policy per first case | Scenario only; key custody/security/legal review may dominate; no cost claim for productionSCITT/TEE |
| Public chain/ZKP/TEE | Unpriced and not required by MVP | Cannot justify purchase/deployment without need, review and Founder approval |

Next gate: independent review of evidence package and need, then Founder decision on a separately scoped public/synthetic interoperability pilot. Any real customer, contact, spending, registry account or implementation beyond this research requires new approval.
