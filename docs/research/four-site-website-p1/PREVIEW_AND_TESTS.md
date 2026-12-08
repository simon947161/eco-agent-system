# Preview, actual tests and remaining acceptance

## Observed execution

The committed JSON files are actual local executions, not proposed tests. `safe_tests.json`: 65 passing assertions using the real contract/controller and fixed engine with a mock renderer. `adapter_tests.json`: 15 passing assertions executing the real adapter against a minimal DOM and simulated iframe ready/navigation messages. `independent_inputs.json`: 15 passing checks, including 64 raw-array parity comparisons across the two existing snapshots. `baseline_reproduction.json`: 30 passing assertions against the old code, including nine **reproduced failures**, not nine fixes. Counts are separate; the 64 array comparisons are not added again to the assertion count.

`safe_tests.json.stateProofs` contains three actual before/after SHA256 comparisons: prepare failure, a throw after the visible-slot switch, and explicit checkpoint restoration. Equality covers serialized state and mock render state, not pixels. Adapter tests also assert that active slot, state summary and committed cutoff survive injected failures. All runners use existing fixtures and zero environmental network requests.

Desktop/mobile rendering, actual DOM event execution inside a browser iframe, accessibility, downloads and visual layout are **NOT_VERIFIED**. The browser tool rejected opening the local `file:` artifact; that path was stopped. No HTTP, alternate browser, raw protocol, shell-driven browser or headless workaround was attempted. See [boundary record](evidence/browser_boundary.json).

## Reproduce from fixed sources

Use existing Node 24 and Python 3 standard library; no package installation is needed. Retrieve or reuse separate checkouts/files at the immutable commits below through an already-authorized GitHub read. Do not replace pins with branch tips or refresh environmental data.

- PR217 assets directory: `docs/research/relationship-explorer` at `a4c360f9b5a2699f7739b8dacc44983df9e07f5b`.
- Previous `docs/research/four-site-drought/live.json`: `be9448ab4d05e2a3eed40c0d5667e5b1dfbb7cb6`.
- Current same path: `a9cd38c97281825b61ddd0b25a74dc2fbdeab787`.
- PR218 baseline runner: `docs/research/four-site-website-p0/audit_contract.cjs` at `2834efeb532b84b2ac6e957eb46fa0731654d0fb`.
- Original viewer: `docs/research/four-site-drought/viewer.html` at PR206 `c710f0ac1fef9d71a9eeb1d8373a1ca313bc41e8`.

From this package directory, substitute actual existing local paths for the example variables:

```powershell
$pr217 = 'C:\review\pr217\docs\research\relationship-explorer'
$previous = 'C:\review\inputs\previous-live.json'
$current = 'C:\review\inputs\current-live.json'
$oldAudit = 'C:\review\pr218\docs\research\four-site-website-p0\audit_contract.cjs'
$oldViewer = 'C:\review\pr206\docs\research\four-site-drought\viewer.html'
node $oldAudit $pr217 $current $oldViewer evidence/baseline_reproduction.json
python build.py --pr217 $pr217 --previous $previous --current $current
node test_safe.cjs
node test_adapter.cjs
python verify_inputs.py --pr217 $pr217
python verify_package.py
```

Reproduction overwrites local evidence timestamps. The published Git commit preserves original receipts. A regenerated package manifest intentionally fails until reviewed and explicitly resealed with `python verify_package.py --seal`; sealing never substitutes for executing the runners. The generated HTML is deterministic for identical source inputs; timestamps reside in receipts, not the HTML.

## Manual preview acceptance checklist — pending

These instructions document future human acceptance in an authorized environment; they are not an instruction to bypass the blocked browser tool. `index.html` is the self-contained review artifact. Open it only through a locally permitted human review process, with external networking disabled. No server, deployment, credentials or environmental refresh is required. Record browser/version, viewport, network log, screenshots, artifact SHA256 and results.

1. Test desktop 1440×900 and mobile 390×844. Start with the explorer unchecked. Verify original site/date/layer controls and play/pause still work; verify no explorer panel, explorer initialization/listeners, engine query or external request. Document keyboard and mobile scroll behavior.
2. Check the explorer and apply. Verify only the exploratory layer appears; source/grid support and fixed commit/blob labels match the selected packet. Explore a null case, select 90-day lag (`NOT_IDENTIFIABLE`) and retain the validation-track refusal. The UI exposes the inherited exploration controls; the validation-track refusal is additionally covered by direct engine tests.
3. Start on the previous snapshot, choose a date, map layer and site. Enable the explorer, run a query and save a checkpoint. Apply the current snapshot, verify date preservation and matching panel/data provenance. Change query or flag, restore, and compare the state-summary fields with the saved state.
4. Inject each fetch/hash/render/commit fault and apply. Confirm no partial candidate becomes active; last-good map/panel/query/cache/cursor/identity remains exact. Confirm failure banner names the committed cutoff. Use stale injection and confirm the explicit stale status. Remove injection before normal work.
5. Rapidly apply candidates, navigate while an update is pending, and restore both flag-off and flag-on checkpoints. Confirm one active frame, no late overwrite and no hung pending work. Check downloads if needed; they are not browser-verified here.
6. Save observed results, including failures. A successful manual run can clear only its specific offline browser gate. Site v7 source/archive, authenticated access, actual restoration and independent staging authorization remain separate; **Staging HOLD** persists.

The exercise clock is visibly identified as a replay clock from the fixed current receipt plus one hour. The stale fault advances it by 40 hours. This permits deterministic offline testing of archived data without editing observations or pretending that they are current. The controller defaults to the actual clock unless explicitly injected.

