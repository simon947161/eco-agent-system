# Conversation Radar / CRP — Resilience P1

2026-12-09 AEDT · #219 sole control · #216 software evidence pointer.

| Category | Point |
|---|---|
| Knowledge | Controller state can be reproduced across process boundaries only when source pins, serialization, derived state and query/config identity are kept together |
| Knowledge | A matching stored hash is insufficient; strict restore rebuilds the full state using the unchanged trusted validator/controller |
| Knowledge | Lost acknowledgement is different from failed commit; checkpoint, queue, applied marker and request status must agree atomically |
| Knowledge | Latest accepted intent and latest committed state are different ordering rules; the former prevents a pending newer view being overwritten |
| Idea | Thin offline adapter around existing PR220/221 primitives, with existing KITTY/Mission Control receipts as the future integration boundary |
| Decision | Current DELL-DORA authorized for this bounded host-independent run; GPU01 hardware handoff remains deferred |
| Decision | Preserve all51 upstream files and nine repairs; no source packet or platform duplication, no prior-suite rerun for counts |
| Decision | Unknown versions/corruption fail closed; finite queue and ledger backpressure instead of silent dropping or indefinite retry |
| Risk | Same-disk backup and process termination do not establish physical resilience or independent-media recovery |
| Risk | Trusted code/pins can be replaced together; local hashes are not signatures, and whole-store rollback needs an independent high-water mark |
| Risk | No real browser persistence/visible-state atomicity, multi-host coordination, scheduler or long-running retention validation |
| Open question | What persistence backend and asynchronous acknowledgement contract should the existing browser adapter use? |
| Open question | Who owns request namespaces, ledger rotation/migration, independent backup and recovery acceptance? |
| Open question | When will permitted Site v7/browser evidence and GPU01-local evidence become available? These are separate gates |
| Next action | Review this fixed Draft and exact new test-code hashes; accept or revise the controller-level prototype scope |
| Next action | Separately authorize any browser integration, independent-media test or system change; keep Staging/science freezes |
| Keywords | ClimateOS, EcoEngine, Mission Control, KITTY, durable checkpoint, immutable provenance, idempotency, stale recovery, offline queue, evidence admission, governance |

Actual observations: final40-check run and immutable input preservation. Interpretation: tested local controller/storage mechanism is viable within its bounded fixtures. Recommendation: review and design the next interface gate. No prediction, production-readiness claim or environmental causal conclusion follows from these observations.
