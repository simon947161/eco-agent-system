# ClimateOS #216 — four-site relationship explorer

**OFFLINE_PROTOTYPE_VERIFIED / EXPLORATORY_ONLY / SCIENCE_PENDING.** An additive extension of the existing four-site map, with a unified evidence index and separate scientific-validation gate. No new platform, production collector changes, merge or deployment. DESF P2-B, C1 and PR187 remain frozen.

- [中文 Founder 简报](FOUNDER_BRIEF_ZH.md) · [实际结果](RESULTS.md) · [执行回执](EXECUTION_RECEIPT.md)
- [统一研究索引](RESEARCH_INDEX.md) · [证据目录](evidence_catalog.json) · [图层登记](layer_registry.json)
- [方法与限制](METHOD.md) · [架构复用](ARCHITECTURE.md) · [接入与回滚提案](DEPLOYMENT_PROPOSAL.md) · [Conversation Radar](CONVERSATION_RADAR.md)
- [离线原型](prototype.html) · [桌面截图](evidence/screenshots/explorer-1440.png) · [手机截图](evidence/screenshots/explorer-390.png)

## Open and operate locally

Download `prototype.html` from this Draft's fixed commit and open it directly in a browser. It includes the permitted fixed data, catalogue, styles and scripts; **no server or internet is required**. GitHub's source viewer does not run HTML. Do not open a public port or deploy it to preview.

1. Use the original map's site selection, metric buttons and date slider.
2. Scroll to “相似条件下，环境怎样变化？”. Select temperature/tolerance, elevation support/range, condition-day rainfall, season, response, grouping and lag.
3. “比较这个条件” shows matched/nonmatched/full-baseline counts and means. Expand actual dates/exclusions; export JSON for every pair and fixed provenance.
4. “Founder 示例 · 90 日” returns `NOT_IDENTIFIABLE` on the84-day window. Unknown measured-site/native-grid elevation also blocks. “科学验证准入” explains the outstanding science gate.
5. Open the catalogue and filter themes. Metadata-only/restricted/missing sources remain links and are not numerically joined. Queries are capped at20 per opening; reopening is not a new independent experiment.

## Reproduce checks (offline)

From this directory, using installed Python and Node:

```powershell
node test_engine.cjs
python -X utf8 verify.py
```

They use only the compiled fixed artifact and local files. They rewrite their own test/result receipts. No packages are installed, and no remote/environmental source is requested. Results must reproduce within1e-9; timing and process-resource measurements naturally vary. The Python checker validates the documented schema invariants, not every possible JSON Schema keyword.

Browser checks use **already installed** Playwright and Chromium:

```powershell
# Set these only if the installed modules/browser are not on your normal resolution path.
$env:NODE_PATH='path-to-existing-node_modules'
$env:CLIMATEOS_CHROMIUM='path-to-existing-chrome-headless-shell.exe'
node test_browser.cjs
```

The actual run used Chromium148.0.7778.96,1440×1100 and390×844, offline `file://`, zero external requests. No download/install step is part of this task. Screenshots and exported query files are test outputs.

## Rebuild the derived view without network

Supply local copies of the exact existing upstream files named in [source_inputs.json](evidence/source_inputs.json). The script rejects other bytes; it does not fetch them or modify either file.

```powershell
python -X utf8 build.py --map path-to-fixed-ClimateOS_Four_Site_Water_Map.html --live path-to-fixed-live.json
```

Map blob `56839d6b0ae484d36deacfc219ddfb2f58a716ea` is identical in PR203 and PR206. Daily commit `a9cd38c97281825b61ddd0b25a74dc2fbdeab787`, blob `485f1aa81950e8042fb166aeb44c84a053db8f67`. The build uses the source file manifest, not a moving branch. Rebuilding requires those two existing artifacts; merely opening/testing the delivered HTML does not.

The exact new remote HEAD belongs in the Draft PR and #216 completion receipt so the package does not contain a circular self-hash. Package file hashes are in [manifest.json](evidence/manifest.json). Current evidence retrieval and all prior-result inheritance are explicitly separated in the index.

Data attribution: Open-Meteo, CC BY4.0; contains modified Copernicus Climate Change Service information2026. Neither the European Commission nor ECMWF is responsible for use. This independent ClimateOS derivative aligns dates and filters fixed modeled records. Other products' source-specific rights are linked; no blanket licence is inferred.
