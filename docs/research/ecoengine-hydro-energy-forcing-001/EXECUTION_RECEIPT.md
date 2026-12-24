# #275 · PARTIAL · awaiting independent review

[ACK](https://github.com/simon947161/eco-agent-system/issues/275#issuecomment-8031910515) before worktree per Founder. HOME-GPU-01 role checked against machine baseline. Codex GPT-6, CPU, A$0, UTC 2026-12-24 conservative 11:49 start incl preflight, clean replay finished 11:55:43, deadline 15:49. Final timestamp and immutable HEAD bound in [#275](https://github.com/simon947161/eco-agent-system/issues/275) and Draft PR outside this commit. Main and origin/main 5b595995bd49403b403b420ef7e26fa664353e89. Clean isolated research/ecoengine-hydro-energy-forcing-001 prior to registration; additions only here. Root AGENTS/AREP 01–14, no nested AGENTS at base. [Registration notice](https://github.com/simon947161/eco-agent-system/issues/275#issuecomment-8031937125), commit c717e71fe1063419beaaea6e4db8dcf601eb4f63, blob e3e6bdcafbc6000b40987f92b8b00d4a5c5e3543.

P0 inventory complete for scoped evidence. P1 station and atmospheric forcing PARTIAL, model state context only, local flux/static evidence blocked. P2 separate water/energy specifications delivered, both closure gates BLOCKED. Causal interface design delivered, intervention BLOCKED. No estimates, process simulation, model execution, training, calibration, production changes, merge, deployment or P3. No credentials or software added.

One new data GET via curl.exe, HTTP 200 at 11:53:10 UTC, 6,165,350 bytes, zero retries. SHA256 b50511f5726bea0d71f88d86112732713524fe4fd435e6623444f149a22b0592. Full URL in manifest.json. Documentation/Git metadata checks separate. No station or T/P acquisition. #272 Git archive extracted in isolation, original verify.py with original station/grid inputs passed both stations. Eight #272 listed blob contents checked against its SHA256SUMS. Direct comparison of 4 × 120 Airport month entries including missing positions passed (station midpoint, PRCP, ERA5 hourly mean, P). Frozen originals remain unchanged.

## Offline replay

Python 3.14.4 standard library. Use git -c core.autocrlf=false archive of review HEAD to a clean copy and enter this directory. Compare checksums before and after. First path requires only Git evidence. Scripts rewrite derived CSV/JSON in the copy.

```powershell
python -B test_admission.py
python -B admission.py
python -B inventory.py
python -B check.py
python -c "import hashlib,pathlib; assert all(hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()==h for h,f in (s.split() for s in open('SHA256SUMS')))"
```

Second path requires local input root $root containing local263/stations.txt, local263/ASN00070217.csv.gz, raw269/217.json, raw275/era.json matching manifest hashes. No raw archives in Git. No silent substitution. Without these files, hourly-to-day, original QC and request identity cannot be independently confirmed from derived files.

```powershell
python -B admission.py $root
python -B inventory.py
python -B check.py $root
```

Clean staged git write-tree archive test, all commands exit 0. Seven groups PASS in 0.564 s including synthetic unit/boundary fixtures and real record mutations. Derived and raw paths each reproduced 12/12 hashes. Contract validation 1,920 entries; separate Decimal grouping by timestamp reproduced all 1,200 new variable-month values from original hours. This is executor verification only. No acceptance claimed.
