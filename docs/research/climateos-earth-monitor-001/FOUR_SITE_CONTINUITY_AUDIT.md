# Four-site map continuity audit — read-only

## Finding

The published-style standalone map is a frozen playback, not a live client. At map blob `60891823804e53c742da83694e89b4b00146f473`, `ClimateOS_Four_Site_Water_Map.html` embeds JSON in `script#frozen`; it has no `fetch()` path. Its metadata say `asOf=2026-12-02`, cutoff 2026-11-25. The matching run receipt is in `docs/research/four-site-drought/runs/2026-12-02/receipt.json`.

The latest data research branch `data/climateos-four-site-daily`, HEAD `5e5389b15cf81742aaaf85856e393b122e75405c`, stores the data in `docs/research/four-site-drought/`; the presumed `data/climateos-four-site-daily/` path does not exist. The ERA5 snapshot advertises common cutoff 2026-12-05. `silo-daily.json` checked 2026-12-11 21:37:51Z reports latest 2026-12-10 and common 2026-12-05, with only two date keys and `interpolated_grid` representation. Thus a latest timestamp does not imply a continuous daily series.

## Pipeline break

The `four-site-drought.yml` scheduled workflow is present only on the unmerged #206 branch, not `main`. Its inspected runs (five) were all `pull_request` events; latest success was run `46970402301` on 2026-12-02 21:04Z. GitHub scheduled workflows operate from the default branch. Even the PR workflow only uploads an Actions artifact retained for 90 days; it does not commit a canonical snapshot or publish the map. The separate manual meteorology workflow defaults `commit_outputs=false`; Pages workflow publishes CCZPS-Lite and does not include this map. Consequently there is no continuous producer-to-consumer path on the default branch. Cache clearing cannot fix stale embedded content.

## Minimal repair proposal (not applied)

1. Founder chooses canonical data path and freshness policy; keep per-source valid-through/cutoff distinct.
2. Separately approve a bounded scheduled publisher on default branch or approved cloud runner. Do not depend on a founder workstation.
3. Publish immutable snapshot plus manifest/hash atomically; only activate after schema, coverage, licence, and date-monotonicity checks. Preserve last good version and mark stale visibly on failure.
4. Generate the four-square map from the exact activated snapshot and approved hosting route; show `retrieved`, `valid through`, representation, source/version, gaps and stale/error state.
5. Validate output-to-manifest hash parity, four site identities, chronological gaps, idempotence, stale-on-error and rollback using fixtures. Add alerting and bounded retries. No historical forecast should be backfilled unless the issue-time forecast archive proves it.

## Evidence boundary

This is repository/configuration inspection, not a live-site/browser cache check. No production settings, secret values, scheduler on GPU01, or real Council data were accessed. No repair was deployed.
