# #216 Website P1 — offline safe integration repair

**OFFLINE_CORE_REPAIRS_VERIFIED / BROWSER_ACCEPTANCE_PENDING / STAGING_HOLD / SCIENCE_PENDING.** All nine PR218 gaps have implemented fixes and passing non-browser regression evidence. Desktop/mobile browser acceptance could not be completed because the browser security policy blocked the local-file URL. This is not unconditional closure of the deployment gates.

Authority: [P1 RELEASE](https://github.com/simon947161/eco-agent-system/issues/216#issuecomment-7529324741); [actual ACK](https://github.com/simon947161/eco-agent-system/issues/216#issuecomment-7529355876). Fixed upstream PR217 `a4c360f9b5a2699f7739b8dacc44983df9e07f5b` and PR218 `2834efeb532b84b2ac6e957eb46fa0731654d0fb`, including reviews6236473120 /6248346422, COMPATIBILITY.md and ROLLBACK.md. Main base `9eb7577e145e76161f9f1cd8509348b19c2904cc`.

The increment compiles the existing PR217 map and panel into one offline artifact. It adds a strict admission contract and transactional view adapter. It introduces no data service, database, collector, deployment or second platform. Existing production sources and research branches remain untouched.

| Entry | Purpose |
|---|---|
| [中文简报](FOUNDER_BRIEF_ZH.md) | Decision and remaining gates |
| [Nine-gap closure matrix](GAP_CLOSURE.md) | Old failure → implemented fix → actual test → acceptance limit |
| [Architecture and contract](ARCHITECTURE.md) | Immutable identity, flag, transaction, concurrency and restoration |
| [Preview and reproduction](PREVIEW_AND_TESTS.md) | Reproducible commands and desktop/mobile acceptance instructions |
| [Execution receipt](EXECUTION_RECEIPT.md) | Actual operations, access boundary, resources and freezes |
| [Conversation Radar](CONVERSATION_RADAR.md) | Knowledge, decisions, risks and next actions |
| [Offline artifact](index.html) | Default-off derived map; no external requests |
| [Source diff](evidence/source.diff) | Exact derivative changes to fixed map template and panel |

## Source files

`contract.js` verifies complete immutable packets and raw/view parity. `controller.js` coordinates candidates, monotonicity, latest-request ordering, navigation, checkpoint and rollback. `adapter.js` prepares an isolated candidate iframe and switches a single active-view attribute after a verified ready receipt; it preserves the current frame until commit succeeds. `build.py` reads only fixed existing assets, produces `index.html` and the source diff, and checks baseline hashes before/after. `host.html` is the small offline exercise wrapper around the original viewer. `input_pins.json` records the immutable inputs.

The HTML contains its two existing Git snapshots and compiled source as a **generated review artifact**, not a new canonical data store. Edit source modules and regenerate; never maintain separate hand-edited copies of the upstream viewer or panel.

The new Draft's fixed remote HEAD is recorded in its PR body and #216 delivery receipt, outside its own Git tree. No live Site v7 render or restoration is claimed. Staging remains HOLD even if later browser checks pass.
