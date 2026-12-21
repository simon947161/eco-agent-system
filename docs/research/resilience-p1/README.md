# Resilience P1 — host-independent durable recovery integration

2026-12-09 AEDT · additive offline prototype · A$0 · Draft only.

**The unchanged PR220 contract/controller now participates in a disposable, durable cross-process recovery path.** Final integration run: **40 checks PASS**. This is controller-level integration, not an installation into the existing browser adapter, production site, collector or scheduler. Staging HOLD; science gates unchanged.

Authority: [P1 RELEASE](https://github.com/simon947161/eco-agent-system/issues/219#issuecomment-7536991667), [host-independent coordination](https://github.com/simon947161/eco-agent-system/issues/219#issuecomment-7536849933), actual [ACK](https://github.com/simon947161/eco-agent-system/issues/219#issuecomment-7537017907). Executor Codex on authorized DELL-DORA. GPU01-specific diagnosis is deferred and does not block this authorized research.

| Fixed input | Full revision | Reused directly |
|---|---|---|
| [PR220](https://github.com/simon947161/eco-agent-system/pull/220) | `d99b035bdceb7a3daaba66c7885d71f04be50586` | `contract.js`, `controller.js`, trusted manifest/packets/explorer engine in `index.html`; nine repairs preserved |
| [PR221](https://github.com/simon947161/eco-agent-system/pull/221) | `c4f717b15327b2145b4f6b0c1581d7c49e000a2a` | `durable_model.py` canonical serialization, hashing, SQLite initialization and backup primitives; transaction pattern extended for real controller state |

Read the [PR220 review](https://github.com/simon947161/eco-agent-system/pull/220#pullrequestreview-6248890151) and [PR221 review](https://github.com/simon947161/eco-agent-system/pull/221#pullrequestreview-6252483997) for prior acceptance limits. Main base: `9eb7577e145e76161f9f1cd8509348b19c2904cc`.

## Read and reproduce

- [Founder 中文简报](FOUNDER_BRIEF_ZH.md)
- [Integration interface and transaction design](INTEGRATION.md)
- [Actual tests and state hash proofs](TEST_EVIDENCE.md)
- [Execution/resource receipt](EXECUTION_RECEIPT.md)
- [Next decision gates](NEXT_GATES.md)
- [Conversation Radar / CRP](CONVERSATION_RADAR.md)

No baseline source or environmental packet is copied into this package. Supply existing authorized local copies of the exact two Draft packages; [baseline_pins.json](baseline_pins.json) describes all51 Git blobs, and [runtime_pins.json](runtime_pins.json) pins the four executable/fixture dependencies. The runner verifies all51 before and after. A missing/mismatched baseline is a stop, not permission to download new environmental data or weaken a hash.

Existing Python3.14.6 and Node24.18.0 were used, standard libraries only. From this checkout root, with the baseline directories as siblings:

```powershell
python docs/research/resilience-p1/test_integration.py --pr220 ../four-site-website-p1-safe-216/docs/research/four-site-website-p1 --pr221 ../unified-resilience-p0-219/docs/research/unified-resilience-p0 --node "C:\Program Files\nodejs\node.exe"
python docs/research/resilience-p1/verify_package.py
```

The runner creates a marked temporary child under the checkout, exercises the one-shot CLI in fresh Python/Node processes, then removes that exact child. Only research evidence JSON is retained. The adapter refuses storage outside such marked disposable children. Do not point it at existing research/private/production databases. No network, publisher, server, browser preview or system shutdown capability is provided.

All repository additions are scoped to `docs/research/resilience-p1/`. Fixed delivery HEAD is recorded externally in the Draft body and #219 completion receipt. No merge, deployment, production modification, paid service, hardware test or scientific release is implied.
