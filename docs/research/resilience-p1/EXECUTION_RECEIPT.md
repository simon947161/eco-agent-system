# P1 execution and resource receipt

Authority: [#219 P1 RELEASE](https://github.com/simon947161/eco-agent-system/issues/219#issuecomment-7536991667). Actual [ACK7537017907](https://github.com/simon947161/eco-agent-system/issues/219#issuecomment-7537017907) preceded implementation. #219 sole control; #216 receives a completion pointer only. One bounded run, one independent Draft; no merged dependency PRs.

Executor: Codex. Host identity actually read as **DELL-DORA**, now explicitly authorized for host-independent software work. GPU01 is **DEFERRED_HANDOFF**, not a blocker for this scope. No GPU01 remote connection/wake or DORA hardware diagnostic occurred.

Base `9eb7577e145e76161f9f1cd8509348b19c2904cc`; branch `research/resilience-p1-durable-integration-219`. Start **2026-12-09 01:25:21 UTC /12:25:21 AEDT**; shared≤4h deadline **05:25:21 UTC /16:25:21 AEDT**. Pre-publication ref check at01:36:22 UTC, elapsed11m01s. Final publication time, fixed remote HEAD and whole-run elapsed are recorded in the external PR/#219 receipt after readback; this file cannot contain its own final commit SHA.

## Commands actually executed

Existing Python3.14.6 and Node24.18.0; no installs. Paths are checkout-relative below.

```powershell
[Environment]::MachineName
node --version
python docs/research/resilience-p1/test_integration.py --pr220 ../four-site-website-p1-safe-216/docs/research/four-site-website-p1 --pr221 ../unified-resilience-p0-219/docs/research/unified-resilience-p0 --node "C:\Program Files\nodejs\node.exe"
python docs/research/resilience-p1/verify_package.py
```

The runner launches the actual `durable_adapter.py` CLI with JSON stdin, fixed upstream paths, a disposable root and database name. [integration_results.json](evidence/integration_results.json) records92 operation entries (including two pairs of concurrent processes), the fault modes/exit codes and exact state hashes. Direct test-only byte-limit injection is identified separately. Every capture/revalidation invokes the original PR220 contract/controller through a fresh Node subprocess; no existing tests are imported or rerun.

| Actual run | Outcome | Purpose |
|---|---|---|
| 01:30:48 UTC | Stopped at capture; UnicodeEncodeError; cleanup/upstream checks PASS | Exposed Windows stdout encoding, [failure retained](evidence/integration_failed_attempt.json) |
| 01:30:59–01:31:28 UTC | Preliminary39 checks PASS,29.286s | Verified UTF-8 fix and initial integration |
| 01:32:46–01:33:17 UTC | **Final40 checks PASS,31.3811595s** | After review strengthened latest-accepted-intent ordering and deterministic coverage; final source hashes recorded |
| Package verification | [package_validation.json](evidence/package_validation.json) | Links, parse, final tested-code hashes, pins and artifact manifest; not extra hardware trials |

The first/preliminary/final runs are not summed into an inflated acceptance count. Only final40 checks describe the delivered implementation. PR220/221 old-suite reruns=0. Baseline51-file identities are verified before/after each runner execution.

## Actual resources and restrictions

| Resource/action | Result |
|---|---|
| Final suite local wall time | 31.3811595s; all three local runner attempts together about60.85s; neither is GPU time or a production RTO |
| Temporary files | 1810476bytes at final pre-cleanup sampling; exact marked root removed; not a peak-RSS or total disk-write measurement |
| Incremental paid services | **A$0**; no paid API/cloud/GPU, purchase, account or subscription initiated; no external billing audit claimed |
| Existing runtime | Python/Node standard libraries only; installs0 |
| Test network/environmental requests | 0; fixed local packets only; repository metadata reads are separate delivery operations |
| GPU/hardware/browser | 0 calls/queries/browser engines; no electrical or live network outage |
| Baseline modifications | 0; all29 PR220 +22 PR221 blobs unchanged |
| Production/site/collector/automation/workflow/data-branch changes | 0 |
| Merge/deploy/system settings | 0; Staging HOLD; science freezes unchanged |

[remote_baselines.json](evidence/remote_baselines.json) records the pre-publication readback of12 frozen Draft PRs, main and the existing data ref. Main and all fixed PRs match. The observed data branch is `a9e4b8e272a1b64ddbaacb4ece94987128db5d72`, which has advanced externally since the previous P0 read; this execution did not read its environmental content or modify it. **The PR220 fixture alias `current` still means its pinned historical `a9cd38c…` packet, not the live branch head.** No attempt was made to rewind it or interfere with the cloud writer.

Final publication must independently confirm the Draft HEAD/body, all new blob hashes, preserved main blobs and refs, and observed Actions runs. Commit uses `[skip ci]`; no workflow is added or altered. Those post-publication results belong in the external completion receipt, not a premature in-commit assertion.

## Interpretation

The original controller/data contract is integrated into the tested local durability mechanism. Real browser adapter/storage, independent media, electrical resilience, long-running governance, Site v7 and exclusive publisher responsibilities remain unverified. GPU01 diagnosis reuses PR221's deferred local handoff. No P2-B/C1, PR187 or P1 null-contour conclusion is changed.
