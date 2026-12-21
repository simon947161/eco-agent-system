# Compatibility audit and exact proposed contract

## Observed input contract

The [pinned live file](https://github.com/simon947161/eco-agent-system/blob/a9cd38c97281825b61ddd0b25a74dc2fbdeab787/docs/research/four-site-drought/live.json) has schema1 and top-level `checkedAt`, `history`, `weather`, `archiveStatus`, `weatherStatus`, `p1Review`. Extra fields should remain preserved by thin readers. `history.receiptSha` is the diagnostics SHA256, **not** the Git commit or blob SHA. The inspected browser viewer links to a mutable branch and does not record the consumed Git SHA.

Four requested representative coordinates must remain exact:

| Identity | Latitude | Longitude | Meaning |
|---|---:|---:|---|
| Dinner Plain | -37.023 | 147.241 | Alpine representative point |
| Batlow | -35.5199 | 148.1472 | Canonical four-site point |
| Tumut | -35.3002 | 148.2251 | Canonical four-site point |
| Wagga Wagga | -35.1082 | 147.3598 | Canonical four-site point |

Requested coordinates differ from returned ERA5 grid coordinates. API elevation is not surveyed-site altitude or native grid orography. Neither is established here. The 27 regional points and external observed stations remain separate identities.

84 unique consecutive UTC dates: 2026-09-09 through 2026-12-01; each daily metric has length84; `soilPrior` has 13 antecedent values. Preserve finite numbers and nulls. `soilDaily` is modeled daily mean 0–100cm storage in mm (volumetric fraction ×1000mm); `soil` is an inherited seven-day view, and `deficit` an inherited 28-day ET0−rain view. The audit rechecks raw daily arrays, not those rolling diagnostics.

| Daily key | Unit / support |
|---|---|
| soilDaily | mm, ERA5 daily mean 0–100cm |
| rain / et0 | mm/day daily totals; ET0 is reference evapotranspiration |
| tmax | °C, daily maximum, 2m air temperature |
| vpd | kPa, daily maximum |
| wind / direction | km/h mean at10m / dominant degrees |
| mslp | hPa, mean sea-level pressure |

All 32 raw-to-view daily arrays passed unit, gzip hash, raw-response hash, requested coordinate, grid-lineage and element parity checks. The four tmax nulls on December1 remain null. Embedded raw source metadata is ERA5 / GMT; `p1Review.status=verified` is a recorded earlier review status, not a new scientific acceptance.

## Fresh offline checks

`audit_data.py`: **65 PASS assertions**, including one that confirms the 32-array recomputation. Do not add 32 to65 as independent tests. `audit_contract.cjs`: **30 PASS assertions**, including **9 gap reproductions**. Scripts are network-free function/byte tests; no UI automation or production code was changed. Receipts contain runtime, timing and hashes.

| Behavior | Actual result | Implication |
|---|---|---|
| Short array, nonfinite value, duplicate date, missing canonical site | Old viewer rejects | Existing guards retained |
| Wrong coordinates, fifth site, absent raw evidence, altered value with unchanged fingerprint, missing tmax, invented source label | Old viewer accepts | Shape-only gate insufficient for new analysis; validates visible map fields, not the full scientific contract |
| Network fetch failure / older checkedAt / regressing cutoff | Prior data retained | Useful existing guards |
| Render exception after assigning candidate data | New data remains assigned; generic failure banner appears | Atomic rollback is not established; code assignment precedes `updateDates()` / `refresh()` |
| Same checkedAt with changed fingerprint | Accepted | Timestamp is not content integrity or immutable identity |
| PR217 units, depth, time support, metadata-only, rights, null-response refusal | Pass | Reuse existing engine/build gates |
| 90-day lag over84-day window / validation track | NOT_IDENTIFIABLE / VALIDATION_BLOCKED | Preserve these refusals |
| PR217 panel startup | Unconditional initialization | Off-by-default flag remains a proposal, not a delivered feature |

The renderer-failure reproduction executes the actual extracted `checkLatest` in a Node VM with injected fetch and render stubs. It demonstrates its data-state ordering; it is not an end-to-end browser exception test or a claim that the live Site encountered the fault.

Fixed descriptive recomputation (temperature20±2°C, rain0–1mm, SON, default API elevation support; future **level**, not causal change):

| Lag days | Eligible pairs | Matches | Mean matched soilDaily mm | Status |
|---:|---:|---:|---:|---|
| 0 | 332 | 69 | 308.5507246376812 | DESCRIPTIVE_ONLY |
| 7 | 308 | 68 | 297.80882352941177 | DESCRIPTIVE_ONLY |
| 30 | 216 | 52 | 278.1923076923077 | DESCRIPTIVE_ONLY |
| 90 | No exact date pairs | 0 | null | NOT_IDENTIFIABLE |

No event independence, causality, held-out performance, roots-at-10cm equivalence or terrain effect is inferred. No P2-B/C1 work was started.

## Browser and backward compatibility boundary

Actual Site navigation reached a login gate. Map desktop/mobile rendering, loaded JS version, consumed data, error state and network waterfall remain UNKNOWN. The requested local desktop rerun (1440×1100) reached `net::ERR_CONNECTION_TIMED_OUT`; the temporary viewport was reset and loopback server stopped. No mobile success is claimed. PR217's earlier 28 browser checks at1440×1100 and390×844 remain **historical evidence only**, referenced at its fixed HEAD; they were not rerun here.

Static and byte checks establish that PR217 reuses the original map and same current data history, while its offline build disables `checkLatest` and uses CSP `connect-src 'none'`. This is appropriate for the offline prototype but cannot replace the production daily-refresh path. Site v7 source bytes were not retrieved, so equality between v7 and either GitHub viewer remains unproven.

## Proposed integration requirements — not implemented

1. Add an explicit `relationshipExplorerEnabled=false` default in the existing viewer build; absent/false means no panel initialization, listeners, query work or extra requests, and old map controls remain functional. True enables only the established descriptive layer; validation gate remains closed. Export records carry flag, viewer hash and immutable data SHA.
2. Resolve a branch HEAD once, then read the exact blob at that commit. Validate the complete candidate and licence/source metadata before switching UI state. Preserve schema1 and old navigation. Do not create another endpoint/store or silently permit longer windows.
3. Stage the candidate render in isolation and commit state only after successful rendering; on failure restore old data, cursor, fingerprint, labels and panel result together. Test corrupt hashes, changed coordinates/units, partial arrays, timeout, stale cache, duplicate/invalid days and renderer exception. Do not merely catch an exception after mutating globals.
4. Show source cutoff and checked/validated/publication ages separately. Existing 36h checked-age and 30h modeled-weather thresholds are inspected code behavior, not newly validated freshness policy. A daily cache check is not environmental observation freshness. Cache identities should include immutable SHA; never show results computed from one snapshot against another snapshot's labels.
5. Verify desktop/mobile flag-off, flag-on, failed update, stale view, source labels, null/lag refusals and exact rollback rehearsal on existing permissible artifacts. Only then seek separate staging authority. This task grants none.
