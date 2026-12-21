# Unified execution receipt — pre-publication evidence

Controlling RELEASE: [#219 /7530199389](https://github.com/simon947161/eco-agent-system/issues/219#issuecomment-7530199389). Actual executor ACK: [7530249062](https://github.com/simon947161/eco-agent-system/issues/219#issuecomment-7530249062). One combined run; #216 is the evidence register, not another execution.

Executor Codex; actual host DELL-DORA; target GPU01 Tumut inaccessible. Base `9eb7577e145e76161f9f1cd8509348b19c2904cc`; isolated branch `research/unified-climateos-resilience-p0-219`. Local package authored in a separate staging folder; no existing checkout or production file changed. Publication uses Git objects based on the existing main tree and changes only `docs/research/unified-resilience-p0/`.

Start **2026-12-09 07:27:54 AEDT** / 2026-12-08 20:27:54 UTC. Shared four-hour deadline **11:27:54 AEDT**. Pre-publication evidence checkpoint **07:42:34 AEDT**, elapsed14m40s. Final publication/verification finish time and fixed remote HEAD are recorded in the external PR body / #219 completion receipt; this file does not falsely claim a self-referential HEAD or that publication had finished before the commit existed.

## Actual commands and results

Commands were run from the isolated package root using the existing Python3.14 / Windows PowerShell. Paths below use checkout-relative names rather than private user-directory paths.

| Actual operation | Result and evidence |
|---|---|
| `[Environment]::MachineName` | DELL-DORA; no hardware inventory query |
| `powershell.exe -NoProfile -File docs/research/unified-resilience-p0/gpu01_readonly.ps1` | Exit3, HOST_ACCESS_BLOCKED, zero hardware queries; [host_boundary.json](evidence/host_boundary.json). Initial guard run20:32UTC; final guard after provider-filter improvement20:42UTC |
| PowerShell `Language.Parser.ParseFile` on that script | 0 syntax errors; GPU01 query paths **not executed** |
| `python docs/research/unified-resilience-p0/simulate_recovery.py --pr220-index ../four-site-website-p1-safe-216/docs/research/four-site-website-p1/index.html` | Exit0; 16 PASS checks, actual3.2199424s, child exits71/72, retained/recovered hash proofs; [recovery_simulation.json](evidence/recovery_simulation.json) |
| `python docs/research/unified-resilience-p0/compute_costs.py` | Exit0; unit/arithmetic anchors and sensitivity monotonicity PASS; [cost_results.json](evidence/cost_results.json) and [CSV](evidence/cost_results.csv). Measurements0 |
| Fixed PR220 Git tree vs all29 local artifact Git blob hashes | 29/29 identical, 524190bytes. Identity verification only, prior suites rerun0; [baseline_integrity.json](evidence/baseline_integrity.json) |
| GitHub readback of11 frozen PRs + main + data ref | 13/13 unchanged; all11 PRs remain Draft/unmerged at check time, full pins in baseline evidence |
| `python docs/research/unified-resilience-p0/verify_package.py` | Package hashes, local links, inputs/evidence/pins and boundary checks; actual generated [package_validation.json](evidence/package_validation.json), not an extra hardware test count |

Bounded model details: 461033 bytes of temporary files at measured pre-cleanup point, temporary directory removed; CPU-only, network0, GPU0, hardware outage0. This file-size measurement is not peak RSS or whole-session disk telemetry. No dependency installs. The software model and cost program use Python standard library only.

Research used public manufacturer/retailer/service pages and approved GitHub reads. Actual limitations included inaccessible CyberPower data-sheet endpoint, non-extracted Eaton interactive runtime points, unavailable GPU01, and carried browser/Site gates. The data-branch URL with encoded slash was rejected by the connector URL validator; an allowed Git ref read supplied the same public branch identity. An initial baseline hash command used a relative parent incorrectly and stopped with FileNotFoundError; resolving the staging root corrected it. Neither error mutated baseline files. Existing browser refusal was **not retried or bypassed**.

## Resource and authority accounting

| Resource/action | Actual disposition |
|---|---|
| Time | One shared≤4h allowance; pre-publication checkpoint14m40s; final elapsed in #219 receipt |
| Incremental paid services / procurement / subscriptions | **A$0**; no purchase, paid API/cloud/GPU service or account creation initiated. No external invoice audit claimed |
| GPU01 hardware queries | 0; host inaccessible |
| Live outage injection / electrical work | 0 |
| New environmental acquisition / model training | 0 |
| Existing PR220 suites rerun | 0 |
| Browser acceptance | NOT_VERIFIED; prior refusal respected |
| BIOS/Windows/automation/site/collector/workflow/data-branch modifications | 0 |
| External contact / automatic escalation | 0 |
| Merge / deployment / Staging / P2-B / C1 | Not performed; remain HOLD/frozen |

The new Git commit uses `[skip ci]` and contains no workflow changes. Remote verification must confirm Draft status, fixed HEAD, complete new-file hashes, unchanged base blobs/main/data/frozen PRs and observed Actions runs. That final check occurs after publication and is reported externally; no future outcome is pre-certified here.

## Deliverable interpretation

Research and disposable model are reviewable. GPU01 root cause, power runtime, browser persistence, Site v7 restoration, independent-media durability, unique publisher and live RPO/RTO remain unresolved. The Chinese brief and joint acceptance matrix identify the future decision gates. Submission is not procurement, deployment or scientific acceptance.
