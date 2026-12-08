# Nine-gap closure record

Scope of “verified” here: implementation plus executed offline contract/controller/adapter regression. **Browser acceptance remains NOT_VERIFIED**, especially the visible behaviors in G7–G9. No gap is declared a passed production deployment gate.

PR218 fixed source remains unchanged. [baseline_reproduction.json](evidence/baseline_reproduction.json) records a fresh run of its30 original assertions, including9 old defects. [safe_tests.json](evidence/safe_tests.json) records65 new assertions. [adapter_tests.json](evidence/adapter_tests.json) records15 tests of the real host adapter with a minimal DOM and simulated iframe messages, explicitly not a browser engine.

| Gap | Prior behavior reproduced | Implemented change | Executed evidence | Disposition |
|---|---|---|---|---|
| G1 | Wrong requested coordinates accepted | Exact canonical coordinates checked independently of returned grid | `G1 wrong coordinates refused` | Fixed and unit verified |
| G2 | Fifth site accepted | Exact site-key sets at history, receipt and raw response; missing sites refused too | `G2 extra site refused`, missing-site test | Fixed and unit verified |
| G3 | Raw provenance absent | Complete evidence receipt, gzip/raw hashes, request support and lineage required | `G3 missing provenance refused` plus raw/hash/support tests | Fixed and unit verified |
| G4 | Altered content with old fingerprint accepted | Trusted commit/blob/SHA256 allowlist, byte verification and raw/view parity | Two `G4` cases; forged newly hashed packet refused | Fixed and unit verified |
| G5 | Required tmax absent | All analysis and existing map arrays required at exact lengths; native null preserved | `G5 missing temperature array refused`, partial/null/nonfinite tests | Fixed and unit verified |
| G6 | Invented source label accepted | Exact source label, model, daily support and licensed reanalysis admission | `G6 forged source refused`, support/rights tests | Fixed and unit verified |
| G7 | Render exception left new data assigned | Candidate state/render isolated; synchronous commit with rollback; failed candidates discarded | Prepare/commit fault tests; before/after state hashes; actual adapter injected-after-switch test | Fixed and mock-transaction verified; real browser pending |
| G8 | Failure banner described mutated candidate cutoff | Failure/stale notice derives solely from retained committed state | `G8 failure label uses last verified cutoff`; adapter cutoff tests | Fixed and mock-DOM verified; real browser pending |
| G9 | Panel always initialized | Explicit default false; strict `===true`; panel scripts/HTML/listeners omitted while off; lazy engine | Four disabled-value tests; OFF document structure and zero engine/query/request adapter tests | Fixed and non-browser verified; real browser pending |

## Additional regression coverage

- Exact date validity, duplicate/gapped days, unknown identity, schema mismatch, incomplete batch, unsupported units/depth/day/grid, unknown rights and forged raw units with recalculated inner hashes.
- Same timestamp with changed bytes rejected at immutable identity gate; separate controller-only synthetic metadata fixture exercises the same-time/different-identity guard. It is not environmental evidence.
- Valid old→new upgrade; regressing cutoff; stale/future checks; repeat packet; out-of-order fetch, late error, out-of-order prepared render and navigation supersession.
- Candidate ready-message mismatch, unrelated-frame messages, failed switch rollback, bounded pending frame cleanup and exact checkpoint restoration.
- Nulls,90-day NOT_IDENTIFIABLE, validation refusal, current-query consistency when form values change after the query cap, and correct older-snapshot provenance.

The prior PR21720-query limit is retained per rendered panel session. An explicitly rebuilt snapshot/flag view is a new panel session; no claim of a global lifetime query budget is made. The task has no search optimizer, fitting, new data access or paid execution. Core clock and session behavior are documented for future review rather than silently promoted into production policy.

## Unresolved acceptance items

Real iframe rendering, cross-frame layout, desktop/mobile dimensions, scroll behavior, real keyboard/input controls, download behavior and browser-level network/error capture remain untested in this run. The simulated-DOM runner does not certify them. Site v7 source/archive, live access/consumed snapshot and production rollback remain separate P0 gates. **STAGING HOLD applies regardless of these offline fixes.**
