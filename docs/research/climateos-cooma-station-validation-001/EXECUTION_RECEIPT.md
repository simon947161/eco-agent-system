# #263 · BLOCKED · execution evidence

2026-12-24 UTC 10:58 conservative start incl preflight, by 11:04 analysis and replay complete, deadline 14:58. Final timestamp and immutable remote HEAD in #263 completion comment to avoid self-reference. HOME-GPU-01 role checked, Codex GPT-6, CPU A$0. No new software, credentials, intervention in production, P3, merge or deployment. See TASKBOOK.md for ACK and prospective registration links. No earlier #263 execution located. Root AGENTS/AREP 01–14 applied, no nested AGENTS in base. Clean separate branch research/climateos-cooma-station-validation-001 at verified main 5b595995bd49403b403b420ef7e26fa664353e89. Only additions here. Read-only references #258 review 8029701843 / #259 28f7bd44a88c36af3982595796ed4563728e17aa and #260 review 8030198134 / #261 1ad473094be3be52dbe26b5349d4662e74e5f5cf.

After registration, three successful NOAA file requests by curl.exe -fsS with byte caps and no retries. Two by-station gzip files 412,519 bytes together plus station metadata 11,441,526 bytes. No ERA5 requests. General web documentation, rights and station-page lookups separate from file transfers. No BoM observation series extracted. Manifest records original file URLs, timestamps, byte lengths and SHA-256. Raw downloads kept outside Git. Archive endpoints can change. Do not silently accept a different snapshot.

From a clean LF git archive of staged audit files, Python 3.14.4 standard library. Set $src to the local directory containing both original .csv.gz filenames. Same-directory outputs rewritten in export only. Never replay on changed inputs. For a new independent acquisition where permitted use the two manifest station URLs, preserving filenames, and verify hashes first.

```powershell
python -B test_audit.py
python -B audit.py $src
python -B crosscheck.py $src
Get-FileHash coverage.*
```

All exit 0. Four synthetic test groups PASS (calendar and integrity, QC/accumulation, coverage, policy/common support). Independent daily set reconstruction PASS both stations, including permissive upper bound. All three file sizes and SHA-256 matched manifest. Output hashes identical on clean replay.

- coverage.csv 0fa73fc888e49ba7569b4797c73740f634fe3575b30093ad943dc5cfbd99105d
- coverage.json f7d3af190d67846ab6ec69f560bb10c33ecff9b2897449ad121619e1efef8ccf

No actual thresholds, event calculation, resampling or B comparison executed. Synthetic tests exercise policy only. No claims about unexamined archives or the underlying completeness of BoM holdings. Independent review pending.
