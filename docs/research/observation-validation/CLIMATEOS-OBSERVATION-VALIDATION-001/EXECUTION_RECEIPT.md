# #258 · SUBMITTED for independent review
[ACK](https://github.com/simon947161/eco-agent-system/issues/258#issuecomment-8027768712) · [preregistration comment](https://github.com/simon947161/eco-agent-system/issues/258#issuecomment-8027806375) · [Draft #259](https://github.com/simon947161/eco-agent-system/pull/259). UTC 2026-12-24 from 09:12Z conservatively including preflight, ~9 min through documentation, final timestamp and full PR/remote HEAD in #258 issue receipt. AUD 0 CPU only. Origin simon947161/eco-agent-system main 5b595995bd49403b403b420ef7e26fa664353e89, clean new research/climateos-observation-validation-001 worktree. AREP 01–14. No edits to earlier worktrees, CI, frozen components, live data or models. No merge, deployment, paid services, training or P3.

Prereg a767ce028d5e7a8b0c16c357d0c3093ab54c2afb pushed and linked before supplementary acquisition. #206 archive inventory printed some raw seasonal values before registration, no paired outcome inspection. Fixed code/data 71d0b568131d65df8b5bad9e6ff8b0dd58ecf642. Four public point GETs via curl.exe, no retries, 1,525,386 response bytes before local gzip, no credentials. Separate three archived SILO sample GETs from fixed #206, hashes matched inputs.sha256.json. Source metadata in manifest.json and DATA_ADMISSION.md.

From this directory Python 3.14.4 standard library, all exit 0:

    python -B study.py
    python -B -m unittest -v
    python -B crosscheck.py

11 tests (10 synthetic edge groups, 1 real output contract check). Repeated study output hashes identical. Additional python -B crosscheck.py PATH_TO_PINNED_COMPOUND_PY with #251 38fbbe3a663771fa95ffd60d37c03ddff4a22043 docs/research/weekly-intake/2026-12-24/compound.py verified 480/480 literal flags. This is executor cross-checking, not independent acceptance.

Output SHA256 LF bytes:
- monthly.csv cf7a7a840d2903a94a25fd766d707cfe5cd5ad4da604f101a0a80e00fefb36fb
- summary.json 07cd4a46cc99c025badd8efaa42136ecb7d4b038827561cfe9e7425619c0e8bb

Added here only: TASKBOOK.md, PREREGISTRATION.md, DATA_ADMISSION.md, manifest.json, inputs/{era1..4.json.gz,silo.json.gz,silo-history.json.gz,silo-seasonal.json.gz}, study.py, test_study.py, crosscheck.py, monthly.csv, summary.json, SCIENCE_REPORT.md, MONITOR_INTEGRATION_SPEC.md, MACRO_EVIDENCE_HANDOFF.md, BRIEF_ZH.md, EXECUTION_RECEIPT.md and HANDOFF_TO_CHATGPT.md. Four full paired series, 10 flags. PARTIAL for independent observation evidence, HYPOTHESIS_ONLY for mechanism and HOLD for Monitor.
