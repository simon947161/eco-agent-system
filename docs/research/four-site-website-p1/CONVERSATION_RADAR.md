# Conversation Radar — Website P1

| Type | Traceable result |
|---|---|
| Knowledge | A passing baseline test can mean a defect was reproduced. The 30 baseline assertions and 95 new checks have different meanings. Raw/view parity and Git byte identity are separate checks. |
| Knowledge | An evidence `receiptSha` does not authenticate a Git commit. Snapshot identity must bind immutable commit, blob, complete bytes, metadata and the raw payload. |
| Idea | Keep the existing viewer/panel as the single source and compile a thin offline transaction adapter. Future data-source connections should reuse the same admission/transaction boundaries. |
| Decision | Explicit false default, no panel work when absent/false, exploratory-only when true; candidate rendering must complete before committing its data and labels. |
| Decision | Latest request wins; user navigation invalidates pending candidates. Explicit restoration uses an opaque retained checkpoint, distinct from normal monotonic updates. |
| Decision | Submit a Draft with core repairs verified; leave browser acceptance pending and Staging HOLD. |
| Risk | Minimal-DOM simulation cannot prove browser layout, sandbox/CSP behavior, downloads, accessibility or mobile interaction. |
| Risk | The visible replay clock must never be mistaken for current observations. The two immutable fixtures are archived evidence, not a live feed. |
| Risk | The inherited 20-query cap is per panel session; rebuilding a panel starts a new session. It is not a global lifetime budget or a scientific multiplicity correction. |
| Open question | Can a future permitted browser review demonstrate flag-off/on, original navigation and rollback at desktop/mobile viewports? |
| Open question | When can authoritative Site v7 source/archive and authenticated access be verified independently? No credentials or access escalation are requested by this delivery. |
| Next action | Review fixed-HEAD source, nine-gap matrix and actual failure evidence. Complete only specifically authorized offline browser acceptance when permitted. |
| Next action | Retain all freezes; do not infer staging, deployment, DESF P2-B/C1 or new scientific-experiment authorization from this PR. |
| Keywords | ClimateOS; EcoEngine; four-site map; environmental exploration; scientific validation; provenance; immutable evidence; offline transaction; feature flag; Staging HOLD; human review. |

Observations are recorded in test receipts. Interpretations are limited to core offline repair readiness. Recommendations concern review and unfulfilled acceptance gates; there are no new environmental predictions or validated scientific findings.

