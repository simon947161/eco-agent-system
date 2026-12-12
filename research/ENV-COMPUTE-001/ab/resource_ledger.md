# Resource ledger — A/B

| Resource | Observed / estimated record |
|---|---|
| Expense | A$0; no purchase or paid API. |
| Download | 0 bytes of source data/model weights; no sample file persisted. |
| GNSS access | DNS lookup failed for GA product endpoints in this host. No successful transfer; request-level byte counters unavailable. |
| GPU | RTX 5060, 8,151 MiB total, ~2,555 MiB used at snapshot. No model job; GPU compute 0 s. |
| CPU / wall | Began after ACK at 2026-12-12 01:26 UTC. CPU seconds not instrumented; do not present as measured. Completion UTC is in commit metadata. |
| Memory | Windows CIM query denied; total/free RAM unknown. |
| Disk | C: free ~296.8 GB at preflight. Exact delta not measured; created source artifacts are expected <100 KiB. |
| Tests | One Python stdlib unittest process; 5 tests; no network, GPU or external packages. |

Within A/B 4-hour cap; C has separate 4-hour cap. No system install, paid service, training data or compute-heavy workload. A future data adapter needs byte/time/VRAM/RAM instrumentation and cap check.
