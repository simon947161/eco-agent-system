# Execution receipt — independent read-only audit

Executor: Codex in the current user-authorized chat. Authority and actual ACK are linked in [README](README.md). Start **2026-12-08 19:38:53 UTC = 2026-12-09 06:38:53 AEDT**. Hard limit **23:38:53 UTC = 10:38:53 AEDT**, maximum4h and incremental A$0. Final remote HEAD / Draft and delivery time are recorded in the PR body and #216 completion receipt after actual remote verification.

## Actual reads and checks

| Operation | Observed result |
|---|---|
| GitHub RELEASE, full #216 comments, PR217 fixed proposal and review6236473120 | Read before ACK; ACK7528920068 read back exactly |
| Main AGENTS, README, ROADMAP, CONTRIBUTING, project-principles | Reviewed; preserve simple, evidence-first, human-reviewed architecture |
| GitHub data ref/tree, ten commits, live change commit, four-commit comparison | Fixed data HEAD and four authorized changed files established |
| Actions runs filtered by live-changing commit and final data HEAD | Both returned0; not an exhaustive historical run inventory |
| Actions workflow listing endpoint | Connector rejected URL with HTTP400 `INVALID_ARGUMENT`; no bypass or escalation |
| Sites get_site, list_site_versions, get_deployment_status | Sanitized v7 metadata and successful publish; no credential use or mutation |
| Relevant ChatGPT automations and recent runs | Active daily publisher chain, paused Site task with no visible runs; unrelated private contents excluded |
| Existing Codex automation configs | One inspected for relevant name/prompt match; no matching publisher |
| `Get-ScheduledTask -TaskName '*Four*Site*'` | `Access to a CIM resource was not available to the client.` Stop this path; no privilege escalation or task action |
| Local collector status/log tail, source read, CSV schema/count | complete4/4;4 current rows and28 forecast rows; local artifacts only; source not executed or republished |
| CUA direct Site navigation, AX tree, screenshot, console error/warn query | Login gate, empty captured console error/warn list **for the gate only**; no map render evidence |
| CUA localhost fixed PR217 page, requested desktop viewport | `net::ERR_CONNECTION_TIMED_OUT`; viewport reset; temporary loopback HTTP server stopped; mobile not attempted after boundary |
| `audit_data.py` |65 PASS;32 raw daily arrays; upstream bytes unchanged |
| `audit_contract.cjs` |30 PASS, including9 gap reproductions; no network/browser/production writes |
| `inventory.py` | Four pinned data blobs and sibling lineage checks; values of restricted/mixed-rights stations not copied |
| `verify_package.py` | Package file/hash/link/scope checks; result recorded separately |

The login screenshot was observed in the tool session; it is not repackaged as a screenshot of the map. Its title and visible text are transcribed in control_plane.json. Prior PR217 screenshots and browser results were read as historical evidence only. No new desktop/mobile pass is claimed.

## Actual local commands

Executed in an isolated staging directory, outside the previous PR217 package. Python3.14 and Node24 were already installed; no package installation occurred.

```powershell
python audit_data.py --pr217 <existing-fixed-PR217-directory> --live <existing-pinned-live.json> --viewer <existing-PR206-viewer.html> --receipt evidence/data_checks.json
node audit_contract.cjs <existing-fixed-PR217-directory> <existing-pinned-live.json> <existing-PR206-viewer.html> evidence/contract_checks.json
python inventory.py --cache <existing-daily-cache> --receipt evidence/snapshot_inventory.json
python verify_package.py
```

The exact upstream references and hashes, runner versions, CPU/elapsed measurements and test records are in the evidence JSON files. Placeholders above denote read-only local paths, not unrecorded downloads. The VM fault test supplies fixture fetch/render functions and never requests the network. The temporary Python HTTP server bound127.0.0.1:8768 and served only the pre-existing public PR217 artifact directory, then exited on Ctrl-C after the browser timeout. It was a local check, not staging or deployment.

## Resource / privacy receipt

- Incremental paid services: **A$0**. No paid API/cloud/GPU, package install, environmental-data collection, bulk download, external contact or automatic escalation.
- Existing connector reads and small Git metadata/source reads; CPU/local memory and wall-time receipts in `evidence/resource_receipt.json`. Connector/network totals and browser child CPU are not independently metered; no invented exact totals.
- Public audit files contain selected relevant metadata and hashes only. No tokens, credentials, access allowlists, private chat prose, local collector source, raw local weather values or unrelated automation content is included.
- No task trigger/enable/disable/delete/update, workflow edit, production collector edit, Site save/deploy, data-branch write, merge or research unfreeze occurred. Only the isolated audit branch, Draft PR and authorized #216 comments are written remotely.
- A final comparison must show added files only beneath `docs/research/four-site-website-p0/`; remote parent/base, tree/blob hashes, Draft state and frozen refs are checked before completion receipt.

## Decision and remaining conditions

**HOLD for separately approved staging.** The audit is complete as a bounded report including observed blockers. Live map/source equivalence, current Windows task state, exact restore feasibility, default-off integration and atomic render rollback are unverified or absent. Address gates in [COMPATIBILITY](COMPATIBILITY.md) and [ROLLBACK](ROLLBACK.md) under separate authority. PR187, PR203/206, PR217, DESF #210 P2-B/C1 and P1's prior null contour increment remain preserved.
