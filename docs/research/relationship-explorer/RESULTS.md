# Actual descriptive results and counterexamples

Input: frozen daily commit `a9cd38c97281825b61ddd0b25a74dc2fbdeab787`; displayed2026-09-09–2026-12-01 UTC,84 days ×4 sites. Maximum temperature is missing for all four sites on December1. All32 raw/view array comparisons passed; no observation acquisition occurred. Source is **reanalysis**, not station truth.

Fixed condition: daily maximum temperature20±2°C, condition-day rain0–1mm, API-returned elevation0–2000m, SON. Response: later daily mean0–100cm modeled storage, mm. Means below are across site-day pairs, not changes or causal effects.

| Lag days / query | Status | Matched n / mean mm | Nonmatched n / mean mm | All eligible n / mean mm |
|---|---|---|---|---|
| 0 / fixed condition | DESCRIPTIVE_ONLY | 69 / 308.551 | 263 / 317.650 | 332 / 315.759 |
| 7 / fixed condition | DESCRIPTIVE_ONLY | 68 / 297.809 | 240 / 315.517 | 308 / 311.607 |
| 30 / fixed condition | DESCRIPTIVE_ONLY | 52 / 278.192 | 164 / 311.232 | 216 / 303.278 |
| 90 / fixed condition | NOT_IDENTIFIABLE | 0 / null | N/A / null | 0 / null |
| 7 / empty check | EMPTY_MATCHES | 0 / null | 308 / 311.607 | 308 / 311.607 |

At lag0, eligible332/336; four missing condition values are excluded. At lag7,28 terminal pairs have no response date and308 are eligible. At lag30,120 terminal pairs are excluded and216 are eligible. Missing-condition counts at lag7/30 are zero **after** lag-date exclusion, not a claim that the source has no missing values. At lag90 there are no eligible dates within the chosen display window; means remain null.

The lag7 matched pool covers50 unique condition dates,2026-09-11–2026-11-21, and response dates2026-09-18–2026-11-28. The full eligible baseline covers77 condition dates,2026-09-09–2026-11-24, and response dates2026-09-16–2026-12-01. Exact, potentially gapped date lists are retained per group and row in [actual_results.json](evidence/actual_results.json).

## Grouped lag7 counterexample

| API elevation group | Matched n | Mean mm | Nonmatched n | Mean mm | Difference mm |
|---|---:|---:|---:|---:|---:|
| API elevation 500–<1000 m | 20 | 333.550 | 57 | 339.947 | -6.397 |
| API elevation <500 m | 43 | 271.907 | 111 | 262.811 | 9.096 |
| API elevation ≥1000 m | 5 | 377.600 | 72 | 377.431 | 0.169 |

The aggregate matched mean is17.708mm below the nonmatched mean, while the low-elevation group's difference is+9.096mm. Thus the pooled narrative does not describe every group. Batlow and Dinner Plain each alone define an upper elevation band; site and elevation cannot be separated. The high group's lag7 difference+0.169mm is near zero descriptively, with only5 matches; it is **not** a statistical equivalence result. At lag30 that group's matched n is only1. Precision of a computed mean is not measurement accuracy; source/model uncertainty is unquantified.

The 55°C/zero-tolerance check returns EMPTY_MATCHES. Unknown surveyed-site or native-grid elevation returns NOT_IDENTIFIABLE. Incompatible units/depth/time, metadata-only sources and unknown rights are rejected. These refusal outcomes are part of the deliverable, not missing success cases.

## Actual verification

- 34 engine behavior checks pass, including missingness, zero preservation, exact calendar lag, unit/depth/support refusal, empty matches, source-type labels, immutability and frozen validation gate.
- 28 browser checks pass across1440×1100 and390×844; Chromium148.0.7778.96; offline file URL; zero external requests and zero JavaScript errors. Map navigation, condition controls, JSON download, metadata catalogue, validation tab and20-query cap are exercised.
- 127 independent Python/provenance/catalogue checks pass. Independent datetime-based pairing and arithmetic match all per-pair values and grouped summaries within1e-9. Four corrupted-input variants are refused.
- 37 catalogue paths/issue links checked; current and inherited refs are explicit. These are software/evidence checks, **not127 independent environmental validations**, and historical768-test or DESF counts are not re-run counts.

The first browser attempt found a missing default browser path; the installed Chromium was used without installation. The next attempt revealed that suppressing the old ENSO section removed anchors used by the original map initialization. The derivative now preserves those anchors; final28 checks pass. See [development log](evidence/development_notes.json). No frozen upstream file was changed.

All science remains PENDING. No continuous-field reconstruction, forecast skill, causal relation or elevation effect has been established. Prior P1 zero contour increment and C1/P2-B freezes remain intact.
