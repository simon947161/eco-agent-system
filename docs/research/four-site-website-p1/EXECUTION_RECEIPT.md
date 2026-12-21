# Execution receipt — #216 Website P1

Executor: Codex in the existing Windows workspace, isolated package `four-site-website-p1-safe-216`. Authority: [Founder RELEASE](https://github.com/simon947161/eco-agent-system/issues/216#issuecomment-7529324741). Actual ACK: [7529355876](https://github.com/simon947161/eco-agent-system/issues/216#issuecomment-7529355876), posted and read back before implementation.

Started 2026-12-09 06:55:20 AEDT (2026-12-08 19:55:20 UTC). Hard deadline 2026-12-09 10:55:20 AEDT: maximum four hours, incremental A$0. Machine [resource receipt](evidence/resources.json) records the package sealing observation; final publication time and fixed remote HEAD are recorded in the PR body and issue completion receipt, outside this commit to avoid a self-referential hash.

## Implemented and observed

- Read fixed PR217/218, their reviews, COMPATIBILITY.md and ROLLBACK.md; preserved existing assets. Compiled an additive derivative of the existing map and panel.
- Reproduced all nine baseline gaps, implemented strict input admission, default-off gating and transactional view/state restoration, and ran actual fault, concurrent-update and input-integrity tests. See [matrix](GAP_CLOSURE.md), [test receipts](PREVIEW_AND_TESTS.md) and [source diff](evidence/source.diff).
- Reused two existing fixed Git snapshots. The previous 45,786-byte artifact was read from its immutable GitHub commit. This is an existing research artifact read, not a new environmental request. No weather/station/data-provider service was queried.
- Verified upstream file hashes before and after; tested immutable Git blob SHA1 and SHA256 identities. `receiptSha` remains an evidence fingerprint, never a Git commit or blob SHA.
- Created the independent branch `research/four-site-website-p1-safe-integration-216` from main `9eb7577e145e76161f9f1cd8509348b19c2904cc`. Only this package is intended for the new Draft. Remote tree/blob equality and branch preservation are checked during publication and recorded in the GitHub completion receipt.

## Access boundary and unresolved acceptance

The local `file:` preview request was rejected by browser security policy because that tool permits only HTTP/HTTPS. Browser execution stopped at that boundary. No alternate transport, browser surface, raw protocol or shell/headless workaround was attempted, and no automatic escalation was requested. Subsequent work was limited to permitted offline source/tests/documentation and the authorized GitHub research delivery.

Consequently, desktop/mobile actual rendering, real-browser old-navigation behavior, visual rollback and download behavior remain **NOT_VERIFIED**. Simulated DOM/iframe readiness tests are expressly not browser evidence. Preview instructions are provided instead of invented screenshots. The report does not claim all release acceptance gates are closed.

Site v7 source/archive and authenticated access remain separate gates inherited from P0. There was no live Site render, production restoration or staging run. The new core contract and state-machine evidence support offline review only; **Staging HOLD / SCIENCE_PENDING**.

## Preserved boundaries

No production website/source, collector, workflow, data branch or automation was modified. No merge, deployment, paid API/cloud/GPU, dependency install, new environmental acquisition or external contact occurred. GitHub ACK, research branch/Draft and execution receipt are the explicitly authorized writes. PR217/218, PR203/206 and PR187 remain fixed. DESF #210 P2-B/C1 and the P1 null contour increment remain frozen. No second platform was established.

## Decision

Submit the implemented core repairs and actual non-browser evidence for review. Keep browser acceptance pending and Staging HOLD. Any future browser/staging/live continuation requires its own permitted access and applicable authorization; this delivery starts none of them.

