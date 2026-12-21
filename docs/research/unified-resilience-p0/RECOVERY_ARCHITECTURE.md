# Dependencies and unified failure recovery

## Reuse inventory

| Dependency | Evidence and current certainty | Recovery consequence |
|---|---|---|
| Existing EcoEngine 半年复查 cloud daily chain | PR218 fixed [writer matrix](https://github.com/simon947161/eco-agent-system/blob/2834efeb532b84b2ac6e957eb46fa0731654d0fb/docs/research/four-site-website-p0/SOURCE_WRITER_SCHEDULE.md) corroborates run to commit; this run does not reread private automation | Preserve it; physical host and exclusive authorship still UNKNOWN. No Box write token, no second publisher |
| Canonical daily Git branch | Fixed audited `a9cd38c97281825b61ddd0b25a74dc2fbdeab787`; four distinct artifacts | Pin commit/blob/SHA256, preserve source types. Network failure does not justify local replacement publication |
| Local Windows four-site collector | PR218 dated source/status evidence: local current/forecast files, scheduler permission blocked | Separate local model-weather history. Current configuration, GPU01 residency and backups unverified; do not disable or migrate |
| Site v7 + browser consumers | PR218 source/archive metadata and access gaps; PR220 browser refusal | Do not infer live source, request or successful consumption from a deployed status. Production restore NOT_VERIFIED |
| PR220 adapter/controller | Fixed [architecture](https://github.com/simon947161/eco-agent-system/blob/d99b035bdceb7a3daaba66c7885d71f04be50586/docs/research/four-site-website-p1/ARCHITECTURE.md) and nine fixes | Preserve strict admission, atomic candidate view, latest request, exact serialized state, default panel off; checkpoints are in memory |
| Existing local private continuity | Main [continuity.py](https://github.com/simon947161/eco-agent-system/blob/9eb7577e145e76161f9f1cd8509348b19c2904cc/cczps_lite/environmental_question_runtime/continuity.py), blob `5d59e6c565624f1ec0b159454cf1fbadbf536f93` | Already has bounded export, content digest, fsync/replace and restore difference preview. Private research records only, **no automatic DB import**. Preserve that privacy and preview boundary |
| Mission Control / ACTP | Existing [crosswalk](https://github.com/simon947161/eco-agent-system/blob/9eb7577e145e76161f9f1cd8509348b19c2904cc/docs/mission-control/research/grok-build/CLIMATEOS_EXISTING_CAPABILITY_CROSSWALK_V0.1.md) documents partial checkpoint and document-driven lifecycle | Reuse Git/Handoff/receipt identities. Do not create another mission platform or claim an existing runtime is fully durable |
| Canonical KITTY | Existing [dispatch context](https://github.com/simon947161/eco-agent-system/blob/9eb7577e145e76161f9f1cd8509348b19c2904cc/docs/context-packets/2026-09-28_ECOENGINE_CLIMATEOS_CODEX_KITTY_DISPATCH.md) requires actual host evidence and canonical entry | KITTY receipt and Mission Control coordination remain distinct from successful local execution. Runtime host, process, port, credentials and backup are UNKNOWN; no Simon/private runtime scans |

## Proposed topology — no installation

```mermaid
flowchart TD
  A[Existing cloud publisher: unchanged] --> B[Canonical Git daily artifacts]
  B --> C[Existing website: consumption unresolved]
  B --> D[Proposed Box: read-only admission and cache]
  D --> E[Atomic local checkpoint plus replay ledger]
  E --> F[Independent versioned backup: future verification]
  D --> G[Existing Mission Control / KITTY receipt path]
  H[Grid] --> I[Separate network UPS]
  I --> J[FTTP NTD plus router]
  I --> D
  J --> D
  K[Optional metered cellular backup] -.-> D
  H --> L[GPU UPS sized from measured load]
  L --> M[GPU01 on-demand compute]
  M -. local research output only .-> G
```

Hardware/software separation limits a GPU outage's impact on the network and cache; it does not prove independence from shared mains, weather, upstream ISP, cell towers, cloud accounts or human availability. No existing service is moved in this run.

## Durable checkpoint contract, proposed integration

One canonical consumer state envelope: schema/version, mission and request identity, fixed source commit/blob/SHA256, actual source cutoff, validation receipt, cursor/query/config, cache identity, adapter version, feature flag, last successful refresh time, and content digest. The trust anchor (approved pin/manifest) must be outside writable payload content; a digest stored beside mutable data detects accidents, not a malicious writer. Never persist credentials in this envelope.

1. Reuse PR220 strict admission and freshness rules **before** constructing a candidate. Restoring bytes must revalidate schema, all source pins and state invariants; stale historical data remains visibly stale. Never refresh timestamps on restore.
2. Proposed local storage transaction writes checkpoint, applied request identity and queue removal together. Idempotence key combines source blob, consumer schema and, for full integration, query/config identity. Single consumer writer; DB lock is not coordination of cloud publishers.
3. For a browser integration, durable write must be acknowledged before claiming restart recovery. Failed persistence keeps previous committed view or explicitly marks the new view volatile. Browser storage eviction, quotas, private mode and startup revalidation require separate real-browser tests; no browser storage implementation is shipped here.
4. Backup via consistent snapshot to a new generation, verify it, then publish a small pointer atomically. Retain last two known-good generations plus one independent offline/device copy. Separate backup trust manifest, encryption and access policy belong to existing continuity governance. Test restore into a disposable location before selecting it. Do not auto-import private research records or overwrite source data.
5. Bounded queue records read-only refresh intent, not publication commands; proposed backoff 30s, 2m, 10m then one attempt/hour, with finite retries and manual review. Collapse duplicate inputs, reject cutoff regression, no busy loop or paid retries. Queue full causes visible backpressure; no silently dropped accepted work. Replay after recovery revalidates current admissibility.
6. Proposed local heartbeat every 5m, warn after 15m; include process generation, committed input identity, last successful validation, queue length, backup age and disk-space state. A separate observer is needed to detect complete host loss. Route through existing approved Mission Control later; no new alert account, scheduler or contact now.
7. Show three separate ages: source observation/cutoff, last successful admission, heartbeat receipt. Network/parse/restore failure displays the last verified cutoff and failure reason; it never promotes cached data to current observations.

SQLite [atomic commit](https://www.sqlite.org/atomiccommit.html) and [online backup](https://www.sqlite.org/backup.html) explain the mechanism used in this experiment. Actual power-loss durability also depends on filesystem, device flush behavior, controller, battery and media; process termination is insufficient proof.

## Actual new experiment, with its limits

[durable_model.py](durable_model.py) uses SQLite DELETE journal/FULL synchronous and existing PR220 packets. [simulate_recovery.py](simulate_recovery.py) executed real child-process exits before/after commit, fresh-process reads, lost-ACK replay, queue rollback/cap, concurrent retries and corrupted local backup cases. [Evidence](evidence/recovery_simulation.json): **16 checks PASS**, including two baseline identity checks and cleanup; this is not 16 hardware tests. PR220 prior suites rerun: **0**.

The queue cap is four requests / 16KiB, each ≤4KiB. Disk-full is an injected exception, not actual drive exhaustion. Backup and primary are temporary files on the same disk; physical-media independence is not tested. The model stores a fixed offline view but does not invoke the PR220 controller/DOM. Its trusted payload hash is supplied by the test harness; full schema, stale policy, browser persistence, encrypted backups and external heartbeat are **design only**. The model's key covers fixed input+consumer schema; arbitrary view/query changes are outside its interface. Empty/uninitialised database recovery is not in the tested scenario. Do not use it as a live consumer service.

## Proposed RPO / RTO and fault matrix

Targets are acceptance criteria to validate later, not achieved service levels. RPO describes allowable lost state; RTO describes recovery time.

| Failure | Proposed behavior | RPO / RTO target | Evidence now / unresolved |
|---|---|---|---|
| Process dies before commit | Keep old checkpoint; retain queue item | Last committed state / ≤15m | Actual model PASS; PR220 integration pending |
| Commit succeeds, ACK lost | Same input replay has no additional effect | 0 committed operations / ≤15m | Actual model PASS, local one-writer scope |
| Concurrent requests or stale input | Serialize local commit, reject regression | Last verified state / next admitted request | Model PASS for input replay; preserve PR220 latest-request semantics during integration |
| Internet or source fails | Cached read-only display; stale/failure label, bounded retry | Source remains last pinned commit / service resumes when link returns | Offline queue mechanism only; physical network test NOT_VERIFIED |
| Short mains outage | Network stays powered; GPU stops new work and checkpoints before shutdown | Proposed app checkpoints ≤15m / ≤15m after stable power | No electrical test; load/runtime/USB shutdown unknown |
| Long outage / upstream ISP failure | Shut down cleanly within reserve; optional cellular only admitted small requests | Data lag grows visibly; no promised live availability | Manufacturer evidence and estimates only |
| Corrupt primary | Verified backup, show old cutoff and revalidate | Backup ≤24h old / ≤2h after usable spare/media available | Same-disk corruption simulation PASS; physical restore pending |
| Both copies corrupt | Fail closed; report unavailable | Canonical remote data can be re-read if retained; local lost state unknown | Actual model PASS; no synthetic values substituted |
| Device/SSD failure | Recover image/config from existing governance plus independent backup | Local-state backup ≤24h / ≤2h after spare available | Independent copy and spare inventory unknown |
| Disk full / permission failure | Keep committed checkpoint, refuse new admission visibly | Last committed state / owner action | Disk-full exception model PASS; real permission/hardware condition untested |
| Clock jumps / browser eviction | Use trusted source identity; uncertain age = stale; fail closed restore | No false freshness / ≤15m for known local backup | Design only |
| Writer conflict / partial data publication | Do not let Box publish; flag mixed snapshot | Canonical publication RPO/RTO not established by this study | Exclusive cloud writer remains unverified |
| Loss of KITTY / Mission Control | Local bounded receipt can be reviewed later; no privilege escalation | Proposed ≤15m local checkpoint / manual coordination | Existing document protocol only; runtime dependency unknown |

Canonical already-published data has zero additional local loss **only while its pinned remote commit remains available**. This is not a guarantee of GitHub retention, provider availability or cloud disaster recovery. Unsaved UI work and private research state have separate backup requirements.
