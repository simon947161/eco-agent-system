# Four-site website continuation P0 — read-only audit

**Decision: HOLD for separately approved staging. Audit deliverable complete with explicit access limits.** No production change or deployment is included. Audit date: 2026-12-09 Australia/Sydney.

Authority: [RELEASE #216](https://github.com/simon947161/eco-agent-system/issues/216#issuecomment-7510465441). Executor [ACK, read back exactly](https://github.com/simon947161/eco-agent-system/issues/216#issuecomment-7528920068). Reviewed [PR217 fixed HEAD](https://github.com/simon947161/eco-agent-system/tree/a4c360f9b5a2699f7739b8dacc44983df9e07f5b/docs/research/relationship-explorer), its DEPLOYMENT_PROPOSAL.md and [independent review](https://github.com/simon947161/eco-agent-system/pull/217#pullrequestreview-6236473120).

This additive audit reuses the existing map, schema, layer catalogue and validators. The scripts read pinned existing artifacts and write audit receipts only. There is no second platform, data acquisition, collector change or integration patch.

| Read first | Purpose |
|---|---|
| [中文决策简报](FOUNDER_BRIEF_ZH.md) | What is known, what is blocked, five next gates |
| [Source / writer / schedule matrix](SOURCE_WRITER_SCHEDULE.md) | Configuration, enabled state, execution and publication kept separate |
| [Compatibility contract](COMPATIBILITY.md) | Exact inputs, actual tests and reproduced weaknesses |
| [Rollback prerequisites](ROLLBACK.md) | Exact version/snapshot targets; restoration support and limits |
| [Execution receipt](EXECUTION_RECEIPT.md) | Actual commands, access boundaries, resource accounting |
| [Conversation Radar](CONVERSATION_RADAR.md) | Knowledge, ideas, decisions, risks, questions and actions |
| [Evidence inventory](evidence/control_plane.json) | Sanitized control-plane and commit/run metadata |
| [Data checks](evidence/data_checks.json) / [contract checks](evidence/contract_checks.json) | Fresh executable evidence; PASS includes reproduced gaps |

## Fixed references

- Audit base main: `9eb7577e145e76161f9f1cd8509348b19c2904cc`.
- PR217: `a4c360f9b5a2699f7739b8dacc44983df9e07f5b`.
- PR203: `86fc57dba0d6da357888932c2f7f2bbaa7ef6bb3`; PR206: `c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8`.
- Current daily branch: `a9cd38c97281825b61ddd0b25a74dc2fbdeab787`; `live.json` blob `485f1aa81950e8042fb166aeb44c84a053db8f67`, SHA256 `24ec96ad598796c3766a330fdadab2358d3b581362673976856058c59cc1b935`.
- Site v7 source commit: `723d24bb6cd224c8ca87745d8eac3ccf51bbefab` **in the Sites source repository**. Its equality to a GitHub viewer commit is UNKNOWN.

The fixed remote HEAD of this new Draft is recorded in its PR body and #216 completion receipt; it is intentionally not embedded in its own Git tree. Frozen PRs and DESF P2-B/C1 remain unchanged. P1's tested zero contour increment remains the prior result, not a newly run scientific experiment.

## Reproduce without downloading new environmental data

Supply existing permissible checkouts/artifacts at the references above. `PR217` is its `docs/research/relationship-explorer` directory, `LIVE` is the pinned `live.json`, and `VIEWER` is the PR206 `viewer.html` (not the older data-branch viewer). Both runners fail if assumptions or assertions disagree.

```text
python audit_data.py --pr217 PR217 --live LIVE --viewer VIEWER --receipt evidence/data_checks.json
node audit_contract.cjs PR217 LIVE VIEWER evidence/contract_checks.json
python inventory.py --cache EXISTING_DAILY_CACHE --receipt evidence/snapshot_inventory.json
python verify_package.py
```

The package verifier checks this audit's manifest and scope. It does not make the live Site accessible or certify scientific claims. Raw local collector files, credentials, access allowlists, private chat prose and unrelated automation contents are not included.
