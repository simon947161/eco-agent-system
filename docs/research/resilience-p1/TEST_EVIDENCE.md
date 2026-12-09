# Actual integration evidence and limits

Final run: **40/40 checks PASS**, 2026-12-09 01:32:46.330621–01:33:17.711782 UTC (12:32–12:33 AEDT), **31.3811595s**. [integration_results.json](evidence/integration_results.json) contains every named check, actual CLI child operation/exit code, concurrency outcomes, before/after state hashes, runtimes, baseline Git blobs and hashes of the exact tested new code.

The40 include baseline identity and cleanup checks plus deliberately synthetic fault/budget fixtures; they are not40 independent physical outage trials. Prior PR220/221 suites rerun: **0**. Invoking PR220 validation during a new integrated restore is necessary execution of the real dependency, not a rerun of its old suite.

## Tested behavior

| Scenario | Actual method | Observed result |
|---|---|---|
| Default OFF and enabled query | Real PR220 contract/controller; embedded original explorer only when ON | OFF engine loads0; ON loads1/query1;32 raw arrays revalidated per admitted packet |
| OFF/ON cross-process restore | Fresh Python command invokes fresh Node validator; compare entire serialized state | Exact state bytes/hash preserved, including query/attempts, cursor, layer, labels, result and immutable provenance |
| Before commit failure | Child `os._exit(71)` after pending transaction writes | Old state hash retained; queue1/pending1/applied2 |
| After commit / before ACK | Child `os._exit(72)` after SQLite commit | New state persisted; queue0/pending0/applied3; retry no extra effect |
| Storage failure | Raise `SIMULATED_DISK_FULL` inside transaction | State, queue and marker counts unchanged; next retry commits once |
| Render preparation/switch failure | Original PR220 controller with non-browser memory renderer | Refusal before durable path; DB bytes unchanged |
| Forged derived state with fresh hash | Alter cutoff label, recalculate state digest | Exact original-controller reconstruction rejects it |
| Incompatible schema/dependency/provenance | Mutate separate envelope identity fields | Specific closed-gate refusal; DB unchanged |
| Queue limits | Four items, duplicate-at-capacity, oversized item; reduced byte-cap synthetic test | Explicit backpressure; duplicate is no-op; no silent loss |
| Same-key concurrency | Two real Python workers fed before waiting, separate Node validators | Exactly one COMMITTED and one DUPLICATE_NO_EFFECT; one applied marker |
| Newer intent still pending | Queue older/newer before any apply; replay older first | Older SUPERSEDED, no premature checkpoint |
| Out-of-order replay | Commit newer first, then older | Newer state retained; old request terminal, no extra applied marker |
| Regressing source with newer request sequence | Queue old source after newer source committed | REGRESSING_SNAPSHOT, no rollback of source identity |
| Different-view concurrency | Two real workers for accepted OFF/ON intents | Older SUPERSEDED, newer COMMITTED; final exact ON state |
| Stale/future recovery clocks | Explicit synthetic dates, separate from actual run timestamp | RESTORED_STALE / CLOCK_UNCERTAIN_STALE; original data dates and hash unchanged |
| Corrupt checkpoint | Change stored body without matching storage digest | CHECKPOINT_HASH refusal, no newly accepted state |
| Same-disk backup | Original PR221 backup primitive plus full P1 validation | Exact state restored with BACKUP_RECOVERY_STALE, primary untouched |
| Both copies invalid or empty | Corrupt backup header / two empty initialized stores | FAIL_CLOSED and null state |
| Incompatible checkpoint despite new storage hash | Change envelope version and recalculate outer digest | ENVELOPE_VERSION refusal on actual restore |
| Applied marker / queued body corruption | Remove marker / alter queue body | Ledger inconsistency refuses restore; bad queue refuses replay and preserves prior state |
| Unsupported storage version | Set temporary DB user_version999 | STORE_VERSION, no automatic migration or write |
| Ledger capacity and storage scope | Synthetic128 terminal receipts / outside-root attempt | LEDGER_BACKPRESSURE / disposable-boundary refusal |
| Cleanup and baseline integrity | Exact marked root removed; all51 original files hashed again | No temporary databases retained; upstream blobs unchanged |

## Four explicit hash proofs

| Proof | Expected/before SHA256 | Observed/restored SHA256 |
|---|---|---|
| ON exact restart | `7a3e6eee35393dda005e486392dd2a55f6b1545de3a1ab7c4d4bafd52b7b6f45` | Same |
| Exit71 rollback | `7a3e6eee35393dda005e486392dd2a55f6b1545de3a1ab7c4d4bafd52b7b6f45` | Same |
| Exit72 persisted OFF | `00934f78d0fd61541e5c7538faa04b3e66ba6bde137f2bc16c36776997124581` | Same |
| Backup ON restore | `7a3e6eee35393dda005e486392dd2a55f6b1545de3a1ab7c4d4bafd52b7b6f45` | Same |

These hash the **full serialized controller state**, not a summary or screenshot. They establish deterministic state recovery in the tested processes, not visual equivalence, scientific skill or authenticity against replacement of trusted code/pins.

## Development correction evidence

The first run stopped at capture with `UnicodeEncodeError` on Windows stdout; its [failed attempt](evidence/integration_failed_attempt.json) is retained. No database was committed; cleanup and upstream identity checks passed. The CLI was corrected to emit UTF-8. A preliminary39-check run then passed. Code review identified that comparing only against the latest **committed** sequence could still allow an older request to commit while a newer accepted request waited. The adapter now checks the latest **accepted** sequence under the transaction lock; a deterministic pending-intent case and stronger concurrent-view expectation were added. The final40-check run above verifies the final code. These reruns corrected implementation/coverage issues, not prior-suite count inflation.

## Untested boundaries

No electrical power cut, actual full disk, storage-controller flush durability, independent backup media, GPU01 telemetry, UPS shutdown, browser engine/DOM/layout, Site v7 archive/live access, production adapter installation, shared multi-host DB, scheduler, remote management, cloud-writer exclusivity or long-running retention was tested. Disk-full was an exception; backup was on the same physical volume. Suite duration is **not** a service RTO. RPO/RTO remain future acceptance targets from PR221, not achieved availability promises.
