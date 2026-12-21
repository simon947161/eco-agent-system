# Incremental integration proposal — not executed

## Read-only status observed in this task

The Sites connector reports the existing [ClimateOS four-site water map](https://climateos-four-site-water-map.minshu.chatgpt.site) as `active`, version7, with a current live URL; metadata update time2026-12-02T22:55:50.990813Z. Its listed daily automation is **disabled**, scheduled for08:40 Australia/Sydney when enabled. This is control-plane metadata, not evidence that a current browser rendering or scheduler execution succeeds.

The current daily data branch was pinned at `a9cd38c97281825b61ddd0b25a74dc2fbdeab787`. `live.json.checkedAt` is2026-12-07T21:44:51.377206Z, source retrieval2026-12-07T21:45:15.212744Z, ERA5 cutoff2026-12-01. The differing check/retrieval times are retained as recorded, not silently reordered. The existence of a newer data commit despite disabled Sites automation does not establish which other writer produced it. This task did not inspect or run the Windows collector or Task Scheduler.

Web-reader requests for the existing Site and GitHub Pages URL both returned tool `Internal Error / not accessible`. **Interactive live render NOT_VERIFIED.** The GitHub connector's `/pages` endpoint was unsupported. The main Pages workflow deploys the CCZPS dashboard on main push or manual dispatch; it does not prove publication of the Draft four-site viewer. The four-site refresh workflow is in the Draft source tree, not the main tree inspected here. No schedule, Site, workflow or deployment was changed. See [repository audit](evidence/repository_audit.json).

## Proposed stages, each requiring separate approval

1. **Review this offline increment.** Review source/data hashes, three non-null lag summaries, nonmatches, sparse groups, metadata-only handling and backwards compatibility. Scientific validation remains blocked. Confirm the map experience is useful before extending data scope.
2. **Choose the existing deployment owner and sole writer.** Reconcile Site v7, the current data-branch writer and Windows history read-only. Name one canonical daily source and one writer; do not enable both the Site automation and proposed Actions backup. Do not copy the regional Snowy Monaro or park stations into the four-site identities.
3. **Integrate behind an off-by-default panel flag.** Add the tested panel to the existing viewer build, preserving `schema:1` daily data, current dates/metric arrays and old navigation. Keep the evidence/layer catalogue alongside the existing research source. No new endpoint/database/platform. Never auto-promote a candidate layer because it is listed.
4. **Update gate.** Build only from a full validated snapshot: four unchanged locations, monotonic cutoff, unique UTC dates, compatible units/depth/support, raw hashes, explicit missingness, source rights and version. Pin the consumed Git SHA and compare it with the receipt, not a mutable URL alone. Recompute descriptors on that immutable snapshot; display stale age and keep last verified data on failure. A longer window or new source requires new review and bounded tests; it does not silently enable90-day scientific claims.
5. **Approve and verify publication.** Founder approval is required before deployment or subsequent execution. If later authorized, check offline and deployed desktop/mobile behavior, immutable version, cache freshness, zero unapproved data requests, source labels, rejection states and existing map controls. No such publication occurs here.

## Rollback

Retain the exact existing Site version7 / fixed PR203 source and last verified data SHA. The panel is additive and can be disabled without changing data schema or collectors. If the new panel errors, restore the previous viewer deployment version after authorization; keep source/data history and the failing receipt. A failed update must never overwrite the canonical data blob with partial arrays. Use compare-and-swap against the read blob SHA for any later approved writer. Do not force-push, rewrite frozen branches, erase evidence or reinterpret unknown fields as zeros.

## Priority next gates

| Priority | Gate | Evidence needed | Execution now |
|---|---|---|---|
| P0 | Offline prototype review | This Draft, exact HEAD, tests/screenshots, rejection cases | Completed for review; no merge |
| P0 | Elevation semantics / question design | Confirm API returned altitude vs DSM/site/grid; enough independent locations | Proposal only |
| P0 | Existing writer/deployment continuity | Read-only owner, live-render, writer and scheduler evidence | No changes authorized by this proposal |
| P1 | Independent observation/data rights | Colocated support, licence, calibration/QC, time availability | Requires separate authorization; C1/P2-B frozen |
| P1 | Scientific protocol | Independent events, season/shared-driver controls, held-out evaluation, multiplicity | Not started |

No approval is inferred from an index entry, successful test, published URL, old taskbook or this proposal.
