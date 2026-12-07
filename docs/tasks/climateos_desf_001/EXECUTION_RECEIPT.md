# P0 execution receipt and reproducible checks
2026-12-08 Australia/Sydney · executor: Codex, current #210 execution session

## Authority and scope

- [Task and RELEASE](https://github.com/simon947161/eco-agent-system/issues/210#issuecomment-7494149053); [actual ACK](https://github.com/simon947161/eco-agent-system/issues/210#issuecomment-7494237684).
- Base main: `9eb7577e145e76161f9f1cd8509348b19c2904cc`.
- Independent branch: `research/climateos-desf-001-p0-210`.
- Addition scope: `docs/tasks/climateos_desf_001/` only. No upstream code/data duplication or modifications.
- Result: **P0_COMPLETE_WITH_EVIDENCE_GAPS; SCIENCE_PENDING**. Separate identification, numerical verification, empirical validation and forecast skill.
- The final commit SHA and Draft PR URL are recorded in the issue completion receipt and PR description; a file cannot include its own resulting Git commit hash without changing that hash.

## Actual checks performed

| Check | Actual result | What it does not establish |
|---|---|---|
| PR155 static source audit | 14 historical/current SHA-256 matches; source AST/interface inventory; PR152 shared-source comparison; archived receipts read | No model import/run, no legacy tests rerun, no fresh empirical validation |
| Fixed four-site snapshot | Git blob match; embedded gzip and 4 raw response hashes match; 32 raw-to-view array checks; 84 displayed dates continuous and unique | Full diagnostics digest not recomputed; no monitoring continuity or independent field validation |
| Corruption controls for snapshot audit | Tampered gzip receipt, duplicate date and changed rainfall rejected as expected | Three targeted corruption cases, not an exhaustive adversarial test suite |
| Missingness/source classes | Four 11-30 maximum temperatures missing; other 9 history fields complete within display window; ERA5 history vs model-current block separated | No claim of zero missingness over the larger source request |
| Small HEAT dimensional arithmetic | 18.4 TW / illustrative 5.101e14 m² = 0.03607136 W/m²; 1.04 W/m² = 530.504 TW; ratio 3.468400% | Illustrative conversion only; not attribution, scenario execution or L2 heat computation |
| Package consistency | JSON/UTF-8, relative file targets, contract gates, source IDs, source/result pins and complete artifact manifest; see machine output | No automatic scientific fact-check or external-link availability guarantee |

See [live audit](evidence/live_audit.json), [reuse audit](evidence/reuse_audit.json), [arithmetic](evidence/heat_arithmetic.json), [package checks](evidence/package_validation.json), [manifest](evidence/manifest.json) and [remote snapshot metadata](evidence/repository_snapshot.json). External access failures and inherited rather than newly verified claims are retained in [sources.json](sources.json).

The first local transfer of live.json contained an extra final newline and therefore differed from the Git blob. Removing that transfer-added newline restored the exact 45,786-byte remote blob; subsequent checks passed with no warnings. No data values were changed. That transfer correction is not evidence of upstream corruption.

## Reproduction

Python standard library and Git are sufficient; no package installation or paid API is required. These commands read fixed objects and write small audit reports. They do not operate a collector or execute a physical model.

From a checkout containing this delivery, obtain the exact public input through GitHub at:

`https://raw.githubusercontent.com/simon947161/eco-agent-system/be9448ab4d05e2a3eed40c0d5667e5b1dfbb7cb6/docs/research/four-site-drought/live.json`

Save the bytes without text normalization as `input/live.json` (45,786 bytes, blob `ff270e3f768f1c583c4b2f6e04d316f48a623829`). The input was read using the connected GitHub tool in this execution; it is not recommitted.

~~~powershell
python docs/tasks/climateos_desf_001/audit_live.py --input input/live.json --output docs/tasks/climateos_desf_001/evidence/live_audit.json
python docs/tasks/climateos_desf_001/audit_reuse.py --repo <public-repository-checkout-with-pinned-objects> --output docs/tasks/climateos_desf_001/evidence/reuse_audit.json
python docs/tasks/climateos_desf_001/audit_arithmetic.py --output docs/tasks/climateos_desf_001/evidence/heat_arithmetic.json
python docs/tasks/climateos_desf_001/validate_package.py
~~~

Replace the angle-bracket placeholder with a checkout containing the PR152 and both PR155 commits listed in the script; the script only uses `git show`. The actual session used an existing local public repository checkout. No fetch/reset/checkout, OS recovery, local collector or private-file operation was needed. The package validator verifies the committed manifest without rewriting it; `--write` is used only to regenerate evidence after an intentional package edit.

## Existing CI and tests, explicitly not rerun

GitHub API reported PR155 run [42997663489](https://github.com/simon947161/eco-agent-system/actions/runs/42997663489) successful at the fixed current PR155 SHA, and PR206 run [46970402301](https://github.com/simon947161/eco-agent-system/actions/runs/46970402301) successful at its fixed SHA. This audit read run status, not fresh job logs. PR155's archived receipt records 29 affected tests, 768 repository tests with one Windows symlink skip, and SCIENCE_PENDING. PR206's inherited P1/P0 receipts record 12/4 checks. These counts are historical evidence only.

No full repository CI or model-test suite is claimed for this documentation package. The new commit requests CI skipping; the local checks above are the verification evidence.

## Resource and boundary receipt

Incremental paid API/cloud/GPU/subscription spend: **A$0**; no purchase or metered API invocation. Work used the authorized included session quota, public-source retrieval and small local standard-library checks. New raw site/weather downloads: none; the existing small public GitHub snapshot was read. Physical/synthetic model runs: **0**. P1–P4 execution: **0**. External outreach, merge, deployment and collector/OS changes: **0**.

Research barriers: primary MCI table not verified; current FeedWatch page unavailable; independent ecological labels/topology/soil data not ready; selected HEAT primary claims unverified; EB–001/exact earlier contour artifact NOT_FOUND within the documented search. These are recorded gaps, not a reason to request the taskbook again. Future work remains gated as specified in [VALIDATION_PLAN.md](VALIDATION_PLAN.md).
