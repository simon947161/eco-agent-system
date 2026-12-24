# #269 · SUBMITTED_PENDING_INDEPENDENT_REVIEW

HOME-GPU-01 verified role, Codex GPT-6. UTC 2026-12-24 conservative start 11:21, clean replay done 11:26:38, deadline 15:21. Final time and fixed HEAD bound externally in [#269](https://github.com/simon947161/eco-agent-system/issues/269) and Draft PR. CPU A$0, no installs or credentials. Root AGENTS/AREP 01–14 applied, no nested AGENTS at base. Clean isolated research/climateos-cooma-station-era5-paired-difference-001 from origin/main 5b595995bd49403b403b420ef7e26fa664353e89. Additions here only. No other task edits.

[ACK](https://github.com/simon947161/eco-agent-system/issues/269#issuecomment-8031195777) · [pre-outcome announcement](https://github.com/simon947161/eco-agent-system/issues/269#issuecomment-8031221237). Registration 276d8ef56e2d25c97099247e894e54a2871b8e25, blob 9a744af063668397be6bbcde489a5e959b6b7cec. Airport checkpoint 0d5e04e0e6e2f265a47aaa2fc2027bc7bab3a360. Three #265 inputs matched. In a separate LF archive of 9a78539731eee006e747d117463d8068f46a36cd ran python -B audit.py $src and python -B crosscheck.py $src. Both stations passed. Original and rebuilt coverage.csv 0fa73fc888e49ba7569b4797c73740f634fe3575b30093ad943dc5cfbd99105d and coverage.json f7d3af190d67846ab6ec69f560bb10c33ecff9b2897449ad121619e1efef8ccf match.

One curl.exe GET, HTTP 200, no retry, 2,508,906 bytes at 11:23:41 UTC, SHA-256 2f19a9ec87c98d28c1c9c8e908e79e73255a68fd8ad92728589bb56e339631ed. Full URL and input receipts in manifest.json. No station download. During optional station setup an encoding change in source triggered the unit guard; restored UTF-8 and confirmed identical Airport outputs. No outcomes changed and no protocol changes.

## Offline replay

Python 3.14.4 standard library. Export LF files via git -c core.autocrlf=false archive from review HEAD into a clean directory. Run in the isolated exported study directory. SHA256SUMS covers 6 data outputs, manifest and preregistration. Compare before and after each run. Derived-only mode needs no outside files.

```powershell
python -B test_study.py
python -B study.py
python -B verify.py
python -c "import hashlib,pathlib; assert all(hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()==h for h,f in (s.split() for s in open('SHA256SUMS')))"
```

Full mode requires exact local #265 stations.txt and both ASN*.csv.gz in $src, and original 217.json in $grid. No raw data committed. Do not substitute moving downloads. Without these files only derived review is possible.

```powershell
python -B study.py $src $grid
python -B verify.py $src $grid
```

Clean git write-tree archive replay, all commands exited 0. Seven synthetic tests passed in 0.114 s. Both derived and full modes reproduced 8/8 hashes. Independent executor arithmetic in verify.py checked daily components, every month and seven modes per station, group metrics and bootstrap endpoints without importing study.py. This is not external ChatGPT review. P0 labelled support only, P1 COMPLETE, P2 NOT_ASSESSED, Visitors PARTIAL. UNKNOWN / SHARED_INPUTS_POSSIBLE. #263 A BLOCKED/B NOT_ASSESSED, Cooma compound NOT_ASSESSED, independent station validation PARTIAL, production HOLD, P3 FROZEN. No merge, deployment or integration.
