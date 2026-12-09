# Integration contract and recovery semantics

## Reuse, extension and scope

[contract_bridge.cjs](contract_bridge.cjs) verifies the fixed upstream file hashes before loading **the original PR220** `SafeContract` and `SafeController`. It reads the two pre-existing packets and trusted manifest from PR220's fixed index; the actual embedded exploration engine loads only for an explicitly enabled panel. No browser/DOM/iframe is launched: the renderer holds a candidate in memory solely to exercise the original controller's prepare/commit/rollback contract.

[durable_adapter.py](durable_adapter.py) imports **the original PR221** model after hash verification and reuses its canonical serializer, SHA256 helper, DELETE-journal/FULL-sync initialization and SQLite backup API wrapper. PR221's generic `apply` and `recover` are intentionally not used as a complete integration: their blob-only key cannot distinguish view/query changes, and generic hash checks do not revalidate PR220 state. The thin adapter extends that transaction pattern with a finite request ledger, strict state reconstruction and explicit recovery status. No upstream file is modified or duplicated.

```mermaid
flowchart LR
  A[Existing fixed PR220 packets and manifest] --> B[Original SafeContract and SafeController]
  B --> C[Versioned candidate envelope]
  C --> D[Validate and enqueue intent]
  D --> E[SQLite transaction: checkpoint + applied + queue + request]
  E --> F[Fresh Python / Node process]
  F --> G[Re-run original admission and reconstruct complete state]
  G --> H[Exact state bytes plus explicit archive / stale status]
  E --> I[Consistent same-disk backup experiment]
  I --> G
```

The `fetchSnapshot` callback returns a fixed local packet; it is not an HTTP operation. No token, collector, publisher, automation, new environmental source or alternative platform exists in this prototype. The existing EcoEngine cloud chain remains untouched; exclusive writer ownership is still a separate unverified gate.

## Serialization and trust boundary

Envelope schema `climateos.durable-consumer.v1` has a closed top-level field set:

| Field | Meaning and check |
|---|---|
| `schema` | Exact version; unknown version rejected, no implicit migration |
| `dependencies` | Exact upstream PR220/221 HEADs, manifest/index/contract/controller SHA256 identities |
| `provenance` | Full immutable source commit, Git blob and SHA256 from trusted manifest |
| `cutoff`, `checked_at` | Derived from the verified snapshot, never refreshed on restore |
| `state_json` | Exact JSON bytes produced by original controller state serialization, UTF-8 |
| `state_sha256` | SHA256 of those exact UTF-8 state bytes |

The state includes batch, identity/proof, flag, cursor, map layer, selected site, query/attempts/result, admitted layer, labels, cacheIdentity and queryIdentity. The wrapper containing it also binds request sequence, request ID and idempotency key to the durable ledger. Database `user_version=101` is checked before use; unsupported stores fail closed without migration.

Restore never trusts a stored digest alone. It selects the packet by the pinned complete provenance, invokes the unchanged PR220 controller/validator, recomputes all derived state and the exploration result, then requires **exact `state_json` byte equality**, envelope derivation equality and ledger consistency. Thus changes to derived labels, cache identity, panel result, query/state fields or dependency identity cannot be accepted simply by recalculating a digest. The original source coordinates, site set, raw gzip/response fingerprints, arrays, units/depth/calendar/support/licence checks are executed as part of admission. No second implementation of those scientific/data checks is introduced.

Baseline files and the new package's pin files/code must themselves come from trusted fixed Git revisions. These local digests are integrity checks, **not digital signatures or authentication against an attacker who can replace the trusted code and pins together**. Private credentials never belong in an envelope. Whole-database malicious rollback to an older internally consistent backup is not prevented by a local-only ledger; any future stronger guarantee needs an independently trusted high-water mark.

## One-shot API and transaction order

The CLI takes `--pr220`, `--pr221`, `--node`, `--root`, `--db` and a UTF-8 JSON command on stdin; stdout is UTF-8 JSON. `--root` must be an existing marked `resilience-p1-*` disposable child of the checkout. The test runner creates it. Unknown paths, links, versions or malformed input are refused; it does not create a long-running service.

| Operation | Input / outcome |
|---|---|
| `init` | New disposable DB only; refuses overwriting an existing store |
| `capture` | `snapshot: previous/current`, optional bounded `view`; returns a verified candidate envelope, **not a persisted commit** |
| `enqueue` | `request_id` plus envelope; revalidates, allocates a monotonic SQLite sequence, stores pending intent; duplicate ID+same body is a no-op; same ID+different body is refused |
| `replay` | Durable `key`; validates existing committed state and queued envelope; atomically applies or returns explicit superseded/rejected/duplicate status |
| `read` | Fresh process revalidates full committed state; returns exact bytes/hash plus separate age/status, or refusal/no state |
| `backup` | New named DB in same disposable root; consistent copy through PR221 helper, then full adapter validation |
| `recover` | Validate primary, else validate backup and label `BACKUP_RECOVERY_STALE`; never overwrite primary. Two invalid/empty copies return `FAIL_CLOSED` and null state |

Successful replay uses `BEGIN IMMEDIATE` and a single commit covering:

1. Checkpoint body+digest.
2. Applied idempotency marker.
3. Removal of the matching queue item.
4. Request ledger transition from PENDING to APPLIED.

A failure before commit retains all four old components; an abrupt exit after commit before ACK preserves all four new components. Retrying an already-applied key returns `DUPLICATE_NO_EFFECT` without replaying its view over a newer state.

Idempotency key = SHA256 of canonical `{request_id, schema, dependencies, provenance, state_sha256}`. This distinguishes different legitimate queries/cursors/flags on the same environmental snapshot. A caller uses the **same request ID and exact body for a retry**, and a new ID for a new intentional view. The prototype's owner namespace is a single local consumer; sharing it across independent callers would require explicit ownership namespacing.

Latest accepted intent wins: a lower durable sequence is `SUPERSEDED` even when the later request is still pending. The comparison and commit occur under the same lock; no older queued candidate can sneak in between them. Source cutoff/check-time regression is refused even for a higher sequence. Superseded/regressing requests are marked terminal and removed from the queue without an applied marker or new checkpoint. A malformed/corrupt queue entry instead remains blocked for review; it is not silently discarded or retried indefinitely.

## Bounded resources and freshness

| Bound | Enforced value |
|---|---:|
| State JSON | 250000 UTF-8 bytes |
| One queued envelope | 300000 bytes |
| Queue | 4 items / 900000 bytes |
| Total request ledger | 128 entries, then explicit backpressure |
| CLI / bridge JSON | 400000 bytes |
| Validator child / test child | 15s / 30s timeouts |
| SQLite lock wait | 5s |

There is no automatic ledger pruning that could lose idempotence history. Long-running retention/migration/rotation is outside this prototype; reaching128 requires a separately designed policy. Queue backpressure is observable, not a dropped receipt. Worker scheduling/backoff/heartbeat are not installed; the caller explicitly invokes each operation.

The controller uses a clearly declared archive admission clock (`packet.checkedAt + 1h`) to reconstruct historical fixtures without altering source timestamps. Recovery uses the actual UTC clock by default, with optional explicit test clocks. Its status is `RESTORED_VERIFIED_ARCHIVE` inside the original 36h check-age tolerance, `RESTORED_STALE` when older, or `CLOCK_UNCERTAIN_STALE` if unexpectedly future-dated. **All are `archive_only=true`**; a recently checked archive does not become current weather. `source_cutoff`, `checked_at`, check age and scientific validation PENDING remain distinct.

`COMMITTED` describes a durable local transaction, not fresh/live/scientifically validated data or successful website rendering. Backup recovery always signals stale/re-admission required, even if its check-age appears recent. A failure after a previous read must leave the consumer's last verified view intact while reporting failure; the one-shot CLI returns no newly accepted state on refusal. Integrating that rule with visible browser state remains a future gate.

## Existing KITTY / Mission Control handoff interface

Reuse their existing task/receipt protocol; no changes made to either system. A future authorized caller may attach this minimal receipt to its existing mission record:

```json
{
  "receipt_schema": "climateos.consumer-recovery-receipt.v1",
  "controlling_issue": 219,
  "implementation_head": "record actual reviewed Git HEAD",
  "operation": "read or replay or recover",
  "request_id": "caller-owned stable retry identity",
  "sequence": 1,
  "status": "RESTORED_STALE",
  "state_sha256": "actual returned digest",
  "provenance": {"commit": "full SHA", "blob": "full SHA", "sha256": "full SHA256"},
  "source_cutoff": "actual source date",
  "checked_at": "original source check timestamp",
  "archive_only": true,
  "scientific_validation": "PENDING",
  "staging": "HOLD"
}
```

This is an interface example, not an executed KITTY receipt or deployed schema registry. Keep local/private mission records under the existing privacy rules and preview-only restore boundary. Only redacted evidence should enter GitHub. No heartbeat messages, automation, remote wake/control or publishing privileges are created.
