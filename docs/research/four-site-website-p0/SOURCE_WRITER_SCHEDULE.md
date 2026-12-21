# Source, writer and schedule evidence matrix

All states are bounded to this audit's read time. Public Git links are immutable where possible. Private connector records are reduced to task IDs, run IDs, timestamps, status and relevant derived findings in [control_plane.json](evidence/control_plane.json); no private chat transcript or prompt is published.

| Component | Configured / enabled | Actual execution evidence | Successful publication / consumption | Assessment |
|---|---|---|---|---|
| ChatGPT task `6abae154fb688191a419caab13024a43` “EcoEngine 半年复查” | Daily 08:40 Australia/Sydney, active; includes four-file daily maintenance plus future half-year review | Run `125dea40-8a14-8329-bc0c-709abb6db4c4`, scheduled 2026-12-07 21:40 UTC; started 21:43:45.886814, completed 21:51:38.049261; six visible completed runs since Dec2 UTC | Latest task result identifies final `a9cd38c…`; Git history, file diff, raw receipt and bytes independently agree | CORROBORATED current daily publication chain. Physical executor host / identity and exclusive authorship UNKNOWN; environment metadata unavailable |
| Sites task `Automation_42e0e089eabc81919b62cfc3f1df7060` “ClimateOS 四地看板每日更新” | Same nominal daily 08:40, disabled / paused | No recorded runs returned; last_run null | No publication attributable to this task | Dormant competing candidate if later enabled; do not enable |
| Windows four-site collector | Source and launcher readable; Task Scheduler CIM read denied | Status run `20261207T203002Z`, complete, 4/4; scheduler text begins Dec8 07:30:01.92 local; source writes local model forecast/current CSVs | 4 current rows / 28 forecast rows / 4 sites / 7 dates; no GitHub publication evidence | Local artifact generation supported. Current task configured/enabled/last-result UNKNOWN. Tail lacks final exit marker, so do not equate JSON complete with Scheduler success |
| Codex local automations | One existing configuration scanned; no task matching four-site / EcoEngine identifiers | No relevant run assessed | None attributable | Narrow inventory only, no changes |
| Proposed PR203 Actions daily writer | `.github/workflows/four-site-water-map-refresh.yml` exists at fixed PR203, absent from inspected main | No Actions runs returned for `7abb460…` or `a9cd38c…` | Cannot attribute latest data to Actions | Candidate only. Workflow inventory endpoint unsupported; global enabled state UNKNOWN |
| Main Pages workflow | Main-push / manual; stages `cczps_lite/dashboard`, not four-site map | Not a four-site publication receipt | Does not establish Site v7 identity | Preserve unchanged |
| Site v7 | `active`, custom access, latest version7 | Deployment `appgdep_6b10a1bd00848191a4b7b3ba3dcfbb10` succeeded 2026-12-02 22:55:06.391857 UTC | Backend publication confirmed; actual browser stopped at login gate | Live map desktop/mobile, request payload, displayed cutoff and stale labels UNKNOWN |

## Commit / run / receipt correlation

[Compare the latest four commits](https://github.com/simon947161/eco-agent-system/compare/be9448ab4d05e2a3eed40c0d5667e5b1dfbb7cb6...a9cd38c97281825b61ddd0b25a74dc2fbdeab787). Exactly these four files changed:

| UTC commit time on 2026-12-07 | Commit | File |
|---|---|---|
| 21:45:58 | [7abb4604016baee612fc99c250a16bcdd3bf1638](https://github.com/simon947161/eco-agent-system/commit/7abb4604016baee612fc99c250a16bcdd3bf1638) | live.json |
| 21:46:16 | [2f2bc691c69e4be6adea777845f876eeca60e274](https://github.com/simon947161/eco-agent-system/commit/2f2bc691c69e4be6adea777845f876eeca60e274) | park-observations.json |
| 21:48:24 | [e741179f3e19c0b0e4ddd72619dbf0b27825fbf0](https://github.com/simon947161/eco-agent-system/commit/e741179f3e19c0b0e4ddd72619dbf0b27825fbf0) | silo-daily.json |
| 21:51:22 | [a9cd38c97281825b61ddd0b25a74dc2fbdeab787](https://github.com/simon947161/eco-agent-system/commit/a9cd38c97281825b61ddd0b25a74dc2fbdeab787) | snowy-monaro-daily.json |

Git author and committer names are `min shu` on all ten sampled commits. These are attribution fields, not proof of the process that executed them. Stronger linkage here is the task run naming the exact final commit, temporal containment, four-file diff and matching receipts. The latest ten commits cover several daily batches; this is not an exhaustive repository writer inventory. Automation discovery also omits some older inactive tasks. No direct API request audit trail or authenticated process identity was available.

## One canonical store, proposed sole writer

Retain the existing `data/climateos-four-site-daily` store with its four separately typed artifacts. Nominate the current active cloud task as the sole daily GitHub publisher for Founder confirmation; retain the Windows collector as a separate local model-weather history unless a later review establishes an actual overlap. Do not turn off the local collector merely because it also has four sites. The paused Site task and Draft Actions writer are potential duplicate publishers, not proven concurrent active writers.

Future ownership changes should use a documented handoff: identify old/new owner and run ID, stop one only under new authority, verify no in-flight writer, lease the full branch HEAD, publish a complete candidate, read back each blob and parent hash, and deduplicate by Sydney run-day **plus input fingerprint and successful receipt**. A checkedAt date alone must not suppress retry of a failed subordinate source. A GitHub Actions concurrency group does not coordinate an external ChatGPT or Windows writer.

## Stale and failure paths

- Site archive may be old while the daily Git branch is new; the actual Site fetch/consume path is unverified.
- Data-branch `viewer.html` blob `daf8b92b032911d44e9c715d4dabdc41ffe68ef3` has no `checkLatest`; it is older than the reviewed PR206 viewer. Avoid treating branch contents as the deployed Site source.
- Network/access failure must keep last verified snapshot and show its actual source cutoff and checked age. Old viewer fetch failures do this at the data-assignment level, but render failures do not guarantee it.
- Null / unavailable provider values retain original dates and provenance; no zero filling, cross-source substitution or station-to-grid promotion.
- `checkedAt` (start/check), source retrieval, successful validation, Git commit, and publication are distinct events. Current checkedAt precedes source retrieval by about 24 seconds; do not silently reorder them.
