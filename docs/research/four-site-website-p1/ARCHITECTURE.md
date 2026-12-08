# Additive offline architecture

The existing PR217 compiled viewer is the baseline. Build-time substitutions remove its unconditional panel and fixed data slot, retain original map/navigation and conservative historical context, and reinsert the panel only for enabled candidates. The exact substitutions are in [source.diff](evidence/source.diff); baseline blob/SHA256 checks are in [build.json](evidence/build.json). Production source is never patched.

```mermaid
flowchart LR
  A[Two immutable existing Git snapshots] --> B[Commit + blob + SHA256 allowlist]
  B --> C[Complete schema and raw evidence checks]
  C --> D[Candidate data and view state]
  D --> E[Isolated original viewer / optional panel]
  E --> F[Verified ready receipt]
  F --> G[One active-view switch and state commit]
  E -->|failure| H[Keep previous data and view]
  G --> I[Explicit offline checkpoint]
  I --> D
```

## Admission contract

Two approved existing packets only: previous commit `be9448ab4d05e2a3eed40c0d5667e5b1dfbb7cb6` / blob `ff270e3f768f1c583c4b2f6e04d316f48a623829`, and current commit `a9cd38c97281825b61ddd0b25a74dc2fbdeab787` / blob `485f1aa81950e8042fb166aeb44c84a053db8f67`. No mutable branch URL is fetched by this artifact. A new snapshot requires an explicit reviewed manifest/build; an attacker recomputing a changed blob is not admission authority. Git blob SHA1 is checked alongside SHA256 and a pinned commit/path relationship verified from GitHub.

Preserve schema1, top-level status/weather/review fields, exact four identities/representative coordinates, finite-or-null values,84 consecutive valid UTC dates,13 antecedent values and all required arrays. Returned grid coordinates/elevation remain distinct from representative point coordinates, surveyed elevation and native orography (the latter two remain unknown).

Provenance includes trusted source type/licence, raw request support, receipt, compressed input hash, raw response hash, GMT support, source units, returned grid lineage and32 daily array comparisons per packet. Rolling soil/deficit values are covered by the trusted complete-file fingerprint; their scientific diagnostics are not newly recomputed. `receiptSha` remains the diagnostic SHA256; it is never used as a Git identity. Near-time model weather is kept separate from ERA5 historical support and observation labels.

Input text is capped250000bytes, encoded gzip250000characters, decompressed JSON2MB and raw calendar366days. Hash validation precedes decompression. No field is repaired by zero filling, inferred depth, guessed altitude or source substitution. No new scientific admission follows a successful software check.

## Flag and UI

The adapter explicitly starts with `relationshipExplorerEnabled=false`. Only boolean true enables the panel. Disabled documents contain no panel HTML, engine/panel scripts, catalogue initialization, panel event listeners or panel query. Shared map bridge/listeners serve existing navigation and transaction receipts; they are not panel listeners. There are zero network data requests in both modes; CSP blocks connect requests.

The original map controls and panel source are reused. The thin host contains only offline snapshot/flag/fault/checkpoint controls. Query results retain the exact consumed commit/blob/SHA256, correct historical range, source labels and refusal states. A form edit after the original panel query cap cannot be misreported as an executed query. Flag-on navigation does not recompute unchanged queries.

## Transaction and ordering

1. Increment a request generation, fetch from the in-memory fixture provider, validate identity/bytes/body and freshness.
2. Refuse regressing cutoff/check time and equal check time with changed content identity. Preserve the selected calendar date across a valid window shift. Construct and freeze candidate data, identity, proof, flag, cursor, layer/site selection, query/attempt, panel result, labels and cache identity before render.
3. Prepare a hidden, isolated candidate iframe using the existing view. Compare its ready receipt against candidate cursor, map layer, site, query, attempt, panel result, fingerprint and displayed date. A mismatching or failing candidate cannot commit.
4. Commit by changing one active-view attribute synchronously; retain the previous frame until success. An injected exception after the switch triggers rollback of the attribute and preserves the controller's entire prior state. Only then publish state/notice and remove obsolete frames. Superseded candidates settle their promises and are discarded; at most one active and one preparing frame are retained.
5. A later request or user navigation invalidates an earlier in-flight candidate. Late errors cannot overwrite a later success notice. Failure notices read only the committed snapshot cutoff/identity. There is no durable cache or database; `cacheIdentity` identifies the exact immutable consumer state.

The actual adapter tests simulate DOM slots and iframe messages. They establish the host's transaction wiring, not browser paint scheduling or real iframe behavior. That remaining acceptance condition is explicit.

## Exact offline restoration

Only locally retained, already verified checkpoints can be restored; invented tokens are refused. A checkpoint includes all immutable state, not merely a file name. Restoration rebuilds its candidate with the same state and uses the same transaction path, bypassing ordinary cutoff monotonicity only for that explicit offline action. At most three checkpoints are retained. Software tests record equal SHA256 before/after across the entire serialized state, and verify exact render-model restoration under mock faults. Active frame IDs may change; exact pixel/DOM serialization is not claimed.

This restores an offline derivative, never Site v7. Site source/archive, access configuration, deployment owner and actual old/new data consumer equivalence are unverified and untouched. No restore API is invoked.

## Time and science

The controller defaults to the real `Date.now`. The offline exercise adapter deliberately injects a visibly labelled replay time (latest archived checkedAt +1hour) and offers a +40h stale fault. This makes old archives reproducible without relabelling them current. Actual test timestamps are recorded separately in receipts. A future production adapter must not inherit the replay clock.

The panel continues to be descriptive ERA5 exploration. Missing tmax remains missing;90-day lag exceeds the84-day window; validation stays blocked. No new independent observation, causal effect, prediction skill, P2-B/C1 experiment or P1 contour improvement is asserted.
