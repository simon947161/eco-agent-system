# HOME-GPU-01 • Codex GPT-6 • UTC 2026-12-24

[Issue #252](https://github.com/simon947161/eco-agent-system/issues/252) · [real ACK](https://github.com/simon947161/eco-agent-system/issues/252#issuecomment-8024841778). Start 07:22:03, GitHub recorded 07:22:14, evidence checkpoint 07:28:39. Final elapsed, remote SHA and PR in issue receipt to avoid a self-referential commit. Branch research/cczps-amoc-001, base 5b595995bd49403b403b420ef7e26fa664353e89. Existing Git worktree family. Machine baseline matched local Windows hostname and RTX 5060 8151 MiB. CPU only, no installation, no paid calls, incremental A$0. Python 3.14.4. Single process, fixed grid memory bound, 900 s guard per sweep, peak RSS not measured.

| command | fixed source / evidence | result |
|---|---|---|
| python -B run.py | 4c30580ea252fa71cdfe3722a6835261aaa4b465 · results/summary.json | 8.142 s wall / 8.031 s CPU. 7084 completed tolerance-specific integrations, zero failures, 3025 censored. 3542 distinct model/forcing/horizon/shock keys. |
| python -B stretch.py | 2cae43446692bc3b1af22cec145d311adbcf7f94 · results/refinement.json | 11.715 s wall / 11.641 s CPU. 11000 distinct T=12 midpoint runs, zero failures, 2307 censored. Post-primary resolution probe only. |
| python -B audit.py | delivered review HEAD · results/audit.txt | 11520 design rows linked to 3840 price cases |
| python -B -m unittest -v | delivered review HEAD · results/tests.txt | 7 passed, 0 failed, 0.214 s |

Deduplicate primary at tol=.01 (1930 returned, 488 near alternate, 1124 unresolved). With refinement: 14542 distinct attempts completed, 0 numerical failures, 3919 censored including alternate-near, 10623 returned. Same starts at different horizons are separate configurations, not statistically independent. Seeds 252–255 only for decision measurement noise. No randomness in ODEs. Bounds and sensitivities in plan, verification and raw tables. Additional in-memory replay of sweep and benchmark vs summary digests 7.826 s wall / 7.797 s CPU (results/replay.txt). Local test evidence only, no CI success inferred. No merge, main edit, deployment, private data or frozen model change.
