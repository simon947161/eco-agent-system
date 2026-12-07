# P1 execution receipt and reproduction
2026-12-08 Australia/Sydney · Executor: Codex, current #210 session

## Authority, isolated delivery and chronology

- [P1 RELEASE](https://github.com/simon947161/eco-agent-system/issues/210#issuecomment-7494890181) and [real ACK](https://github.com/simon947161/eco-agent-system/issues/210#issuecomment-7494940440).
- Independent branch `research/climateos-desf-001-p1-210`, main base `9eb7577e145e76161f9f1cd8509348b19c2904cc`. Local P1 staging is separate from existing public runtime checkout and P0 files; all remote additions are under `docs/tasks/climateos_desf_001/p1/`.
- Runtime `a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30`; fixed P0 `c1e762091e46227af7a1857abaa22239dbde5e7c`. No upstream code is copied, edited or merged.
- Registration `0a55fc1f2c13878e6338e8ee4512194931b737ed` at 2026-12-07 20:27:59 UTC. Six remote blobs matched local bytes before computation.
- One suite started 2026-12-08 07:28:18.277115 AEDT and finished 07:28:27.607025 AEDT. The raw clock records are UTC. [Remote timing evidence](evidence/registration.json)
- Final remote HEAD is recorded in the Draft PR and #210 completion receipt, avoiding a self-referential commit hash inside its own file.

## Commands actually executed

Initial and revised pre-computation code received AST-only syntax checks; these did not import models. After the registration commit and remote blob verification:

~~~powershell
python -B docs/tasks/climateos_desf_001/p1/run.py --runtime <existing-public-checkout-at-PR155> --registration-commit 0a55fc1f2c13878e6338e8ee4512194931b737ed
python -B docs/tasks/climateos_desf_001/p1/review_results.py --pack --write
python -B docs/tasks/climateos_desf_001/p1/review_results.py
python -B docs/tasks/climateos_desf_001/p1/validate_artifacts.py --write
python -B docs/tasks/climateos_desf_001/p1/validate_artifacts.py
~~~

The placeholder denotes the existing public checkout supplied to the actual command; Python imported pinned source there without writing bytecode. It must contain the exact mapped Git sources. There was one experiment command, 36 worker cases, no model rerun. Later commands read/archive/check results only. No legacy 768-test suite was rerun.

The first ad hoc post-processing listing used a case-insensitive file glob and also matched summary.json; it stopped with KeyError before producing a report. The permanent reader uses an explicit filename pattern and validated exactly 36 cases. This was a result-listing error, not an experiment/conservation/rollback failure, and caused no additional model run.

The raw run streams are canonically published in [run_logs.zip](evidence/run_logs.zip), SHA-256 `d55e9b1557466b15c09dc193c422112bd1113bb5f2dad9ed7d677842c8f84061`, 160,553 bytes. ZIP packing preserves each member's bytes; member hashes are in [metrics.json](evidence/metrics.json). Readable CSV/metrics and supervisor summary are derived views with explicit lineage. The temporary uncompressed local run directory is excluded from publication.

## Checks and measured resources

All 36 cases passed with 51 targeted controls, 9 intended rollback tests and 0 unexpected failures. Native and independently reconstructed closure maxima, convergence and limitations are reported in [RESULTS.md](RESULTS.md). The archive includes all empty stderr files; absence of stderr is checked explicitly.

| Measured controlled-suite resource | Actual | Founder limit |
|---|---:|---:|
| CPU, workers plus supervisor | 11.875 s | 600 s |
| Maximum single-worker CPU | 0.390625 s | 60 s |
| Wall elapsed, full suite | 9.331899 s | Recorded; stricter per-case 50 s watchdog |
| Maximum single-case wall | 0.417828 s | Stricter guard 50 s |
| Sum of parent/worker peak working sets, conservative upper bound | 51,257,344 bytes =48.8828125 MiB | 1 GiB |
| Code/metadata/raw logs present at run end, before final summary write | 1,602,936 bytes | 25 MiB new output |

The first archive/analysis pass used 0.046875 s local CPU and zero model runs. Later verification CPU is recorded separately in [package validation](evidence/package_validation.json). OS timing resolution and last process sampling limit displayed precision; values are observations, not promised performance. The suite's CPU measure includes imports and supervisor overhead, not remote GitHub tool processing or human/agent authoring time.

Process-local limits were successfully set/read back before each worker's RUN handshake: parent working set 256 MiB, worker working set 512 MiB, worker commit 512 MiB, job user CPU 50 s. Supervisor checks total user+kernel CPU, wall and file size. It refuses an existing run directory, stops on any failed case, and never retries. No hard-failure scenario occurred, so this run does not empirically demonstrate every kill path under an actual resource exhaustion attack.

[Final package manifest](evidence/manifest.json) covers publication bytes; [package validation](evidence/package_validation.json) checks the final footprint including retained local run files against the 25 MiB cap. Extra paid expenditure A$0; no package installation, data acquisition, paid API, cloud/GPU, deployment or merge.

## Reproduction versus new execution

Offline review needs only Python standard library and the published archive:
`python -B docs/tasks/climateos_desf_001/p1/review_results.py`.
It does not import runtime code or execute a model. Package verification also stays offline.

A physical reproduction is a new run and must remain separately accounted within its authorization. Use a fresh isolated checkout with no `evidence/run/`, the fixed runtime sources and Windows process APIs; do not erase the original logs or rerun automatically. The supervisor records Python version, current file hashes, timestamps, process metrics and all results. Linux execution is not silently substituted because the resource guard is Windows-specific.

P1 numerical verification is complete; empirical ecological validation and forecast skill remain pending. P2, merge, deployment and any old frozen computation remain unauthorized.
