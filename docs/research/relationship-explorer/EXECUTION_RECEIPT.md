# Execution receipt — #216

Executor: Codex. ACK: https://github.com/simon947161/eco-agent-system/issues/216#issuecomment-7509437779 . Authorized scope: #216 dual-track index, existing-map offline exploration and validation design. Original DESF P2-B/C1/PR187 remain frozen.

Base main `9eb7577e145e76161f9f1cd8509348b19c2904cc`; isolated branch `research/climateos-relationship-explorer-216`. Started2026-12-08 07:21:50UTC /18:21:50AEDT. Package snapshot 2026-12-08T07:40:12.294950+00:00; 18.37 elapsed minutes at this snapshot, versus4h hard cap. Publication completion time and exact remote HEAD are recorded in the Draft and #216 receipt after remote verification; no self-referential commit hash is embedded here.

## Actual commands and outputs

```text
python -X utf8 build.py --map <verified fixed existing PR203/206 map> --live <verified fixed existing daily live.json>
PASS:32 raw/view array comparisons,4 canonical locations,84 displayed days; source files unchanged
node test_engine.cjs
PASS:34 tests,0 failures; five fixed queries (69/68/52/0/0 matches)
node test_browser.cjs
PASS:28 checks, Chromium148.0.7778.96, desktop1440x1100/mobile390x844, offline file://
python -X utf8 verify.py
PASS:127 independent arithmetic/provenance/catalogue checks, tolerance1e-9
```

Exact structured results: [engine](evidence/engine_tests.json), [browser](evidence/browser_tests.json), [independent](evidence/independent_checks.json), [input](evidence/input_audit.json), [actual per-pair calculations](evidence/actual_results.json). Screenshots under `evidence/screenshots/`; exported browser query records are retained as test evidence. Initial browser environment and compatibility failures are preserved in [development notes](evidence/development_notes.json), not represented as passing runs.

## Resource and governance

IncrementalA$0;15 existing repo artifacts375,424bytes. Final engine batch wall20.941ms /CPU31ms /end RSS56836096bytes. Browser test runner wall7520.306ms /runner CPU531ms /runner RSS131506176bytes; browser child CPU unmetered. Independent checker CPU0.015625s. These are measured component values, not an invented total host peak. Detailed limits and unmetered components in [resource receipt](evidence/resource_receipt.json).

No environmental provider acquisition, production collector/model run, paid API, cloud/GPU job, external contact, account, new dependency, merge or deployment. No old worktree/source modified. Publishing uses new paths only under `docs/research/relationship-explorer/` on the isolated branch; frozen-ref and remote blob verification are recorded after publication.

Science stays PENDING.90-day response, measured-site/native-grid elevation and independent observational validation are not identifiable/admitted here. Further execution/deployment needs a separate Founder release. See [Founder brief](FOUNDER_BRIEF_ZH.md), [CRP](CONVERSATION_RADAR.md) and [integration proposal](DEPLOYMENT_PROPOSAL.md).
