# Execution receipt • UTC 2026-12-24

[Issue #256](https://github.com/simon947161/eco-agent-system/issues/256) · [ACK](https://github.com/simon947161/eco-agent-system/issues/256#issuecomment-8025615016) · [Remote preregistration notice](https://github.com/simon947161/eco-agent-system/issues/256#issuecomment-8025640729).

Codex GPT-6. HOME-GPU-01 matched Windows hostname against the existing local machine baseline without publishing hardware identifiers. Start 07:50:58, checkpoint 07:59:28, deadline 11:50:58. Final elapsed and fixed PR head in issue receipt. CPU only, no installation, paid service or cloud compute. Incremental A$0 per executor, no independent billing telemetry. Local loopback only. Existing worktree family, research/cczps-apc-001 based on 5b595995bd49403b403b420ef7e26fa664353e89. Same AGENTS.md as P1, embedded AREP v1.0 rules 01–14 with canonical f701c5cfa1ad4490f172e11651b63a12dd751239. P1 frozen SHA unchanged.

| Checkpoint | Immutable Git commit |
|---|---|
| Protocol and config pushed before execution | 8e2d7eec87b295c0a7f604dd521ffa082372c595 |
| Initial tested kernel | 38c7db716b9cd84c25223f0373f98099e610b9cf |
| CLI encoding correction | 5f8dbb1e3c9ddff4086d9121db22f2f9f71906e4 |
| Grid key correction and actual formal code | 77298f0698c07683d9bb8afc9e705ca867d5879d |

Formal command python -B apc.py run --out results. results/receipt.json records 07:55:53.783988 to 07:56:03.653939, internal 9.876 s wall, 9.781 s CPU, 6144/6144 cases, 0 numerical failures. results/process.txt records exit 0, sampled Windows peak working set 105299968 bytes (200 ms polling, may miss final peak). Reproduction 9.765 s wall / 9.578 s CPU. Cost figures inside experiments are abstract utilities. The three repeated controls (seed, shock/rate/noise common draws, and paired price variants) do not yield independent statistical samples. See README for tests and replay. The commits and timestamped comment document the protocol before the run, not an independently supervised blind trial.
