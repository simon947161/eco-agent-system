# Rollback prerequisites — plan only

**No Site restore, data-branch rollback, access change, save or deployment was attempted. No end-to-end rollback pass is claimed.** The offline fault test reproduced absence of guaranteed rollback in the reviewed updater.

## Exact retained baseline for a future increment

| Layer | Baseline |
|---|---|
| Site | `appgprj_6b0f2711f0dc819193a176b22d0877a4` |
| Current saved version7 | `appgprj_6b0f2711f0dc819193a176b22d0877a4~appgver_ac173535659c8191ae78437d34ca8b45` |
| v7 Sites source commit | `723d24bb6cd224c8ca87745d8eac3ccf51bbefab` |
| v7 archive digest | SHA256 `0512a7b7b0641455e37e8d1bdfe16f7f31a3eb39b8fe887e616852ff18b4949a`, 634880 bytes, 21 files (control-plane metadata) |
| v7 successful publish | `appgdep_6b10a1bd00848191a4b7b3ba3dcfbb10`; 2026-12-02T22:55:06.391857Z; env revision0 |
| Data baseline | `a9cd38c97281825b61ddd0b25a74dc2fbdeab787`; four blob IDs in snapshot_inventory.json |
| live.json baseline | blob `485f1aa81950e8042fb166aeb44c84a053db8f67`; SHA256 `24ec96ad598796c3766a330fdadab2358d3b581362673976856058c59cc1b935` |
| Reviewed prior GitHub viewer | PR206 `c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8`, viewer blob `5b81bd94c242667239239b83fd0488682dddde52`; not proven equivalent to v7 |

The immediately older saved v6 also exists: version ID suffix `appgver_b4ca3fca544c8191b77ef16849890599`, source `926ac1820bf2d0eaa8a3e212f392507900eccaad`, archive SHA256 `06ce6a2d851bfefe4b0c925c1558e8d40ba7ec34f9f4f5730c881792797eb33e`. It is historical evidence, **not the default rollback target for a future PR217 increment**. That target is the current v7 baseline. Neither archive's bytes were retrieved or rebuilt in this task.

## What restoration support was actually established

The connected Sites tool advertises `sites_deploy_site_version(project_id, version_id)` for an exact saved version and current audience. This establishes an available restore mechanism in principle. The method was discovered, not called. Availability of the exact archive at future restore time, restored assets/routes, build dependencies, private access behavior and restored data fetching remain untested. No source-write credential or bypass token was requested or used.

Read-only version metadata alone cannot prove that the old source can be rebuilt or that a restored browser will fetch the desired snapshot. Pin the viewer and data separately. Restoring v7 while it still reads a mutable data URL does not restore the old data. Conversely, restoring data alone does not restore the viewer. Access configuration is independent and must not be widened during a restore.

## Required rehearsal before staging approval

1. In an authorized read-only review, obtain/verify the actual v7 source/build archive and exact data blobs; prove SHA256, build prerequisites, source/version mapping and current access behavior. If inaccessible, HOLD.
2. In a disposable offline workspace, exercise flag-off baseline, flag-on increment, corrupt/incompatible/partial update, fetch failure and render failure. Confirm the full old data/UI state survives failure. Verify exact baseline bytes after a local restoration, not just a success message. Record tests/screenshots and independent review. This was not completed here because source access and browser rendering remain blocked.
3. Keep immutable successful release manifests linking Site version/source/archive, Git data HEAD/blobs, source receipt, flag, schema, units and access-policy revision. Never include credentials or allowlists in public evidence.
4. If later approved staging or production fails, the authorized owner chooses the exact saved v7 baseline and pinned verified data; checks deployment status and actual desktop/mobile render; reports consumed hashes, cutoff and explicit rollback/stale banner. Do not infer authority from this plan.
5. Do not force-push or rewind the canonical daily branch. If a data correction is required, use a new explicitly approved corrective commit with parent/head lease and retained incident receipt. A rollback to an older fixed consumer snapshot must be visibly labeled and must not silently evade the normal monotonic-cutoff gate. Any writer handoff requires separate approval.

## Stop / HOLD conditions

Missing source/archive or snapshot hash; no authorized live render; inability to restore exact prior view/data/access state; absent feature flag; non-atomic failure path; uncontrolled competing writer; licence or support mismatch; invalid/null conversion; unclear automation execution identity; any paid-resource, access or four-hour limit. Preserve original evidence and frozen research. No fallback new platform or unapproved data fetching.
