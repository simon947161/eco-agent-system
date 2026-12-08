# Unified ClimateOS Resilience P0 — #219

2026-12-09 AEDT · research / disposable offline model · Draft only · incremental A$0.

**GPU01 diagnosis: HOST_ACCESS_BLOCKED. Deployment, staging, procurement and scientific progression: HOLD.** The new offline process-recovery experiment passed; this does not certify a UPS, GPU01, a browser, or the production website.

Controlling authority: [unified RELEASE](https://github.com/simon947161/eco-agent-system/issues/219#issuecomment-7530199389). Actual [executor ACK](https://github.com/simon947161/eco-agent-system/issues/219#issuecomment-7530249062). #216 remains the software evidence register. The unified RELEASE permits bounded disposable offline simulations, superseding the original issue's later-phase simulation restriction for this run only.

| Read first | Purpose |
|---|---|
| [Founder 中文简报](FOUNDER_BRIEF_ZH.md) | Decisions, costs, uncertainty and HOLD gates |
| [GPU01 diagnosis](DIAGNOSIS.md) | Redacted observations, competing causes, safe commands |
| [Hardware and network](HARDWARE_OPTIONS.md) | Source-backed options, sockets, batteries, runtime and TCO |
| [Dependency and recovery architecture](RECOVERY_ARCHITECTURE.md) | Existing system reuse, durable checkpoint design, fault matrix |
| [Joint acceptance and V0–V4](ACCEPTANCE_AND_ROADMAP.md) | Future tests, owners, stopping conditions |
| [Sources](SOURCES.md) | Dated primary/retailer evidence and access limitations |
| [Execution receipt](EXECUTION_RECEIPT.md) | Commands, real results and resource accounting |
| [Conversation Radar](CONVERSATION_RADAR.md) | Knowledge, ideas, decisions, risks, questions, next actions |

## Fixed baseline, preserved by reference

Repository base: `9eb7577e145e76161f9f1cd8509348b19c2904cc`. This independent addition starts from main, not from a merge of the three Draft PRs. Their implementations remain canonical in their own fixed revisions; no copied platform or production writer is introduced.

| Baseline | Full HEAD | Reuse |
|---|---|---|
| [PR220](https://github.com/simon947161/eco-agent-system/pull/220) | `d99b035bdceb7a3daaba66c7885d71f04be50586` | Nine software fixes and their existing evidence; review [6248890151](https://github.com/simon947161/eco-agent-system/pull/220#pullrequestreview-6248890151) |
| [PR218](https://github.com/simon947161/eco-agent-system/pull/218) | `2834efeb532b84b2ac6e957eb46fa0731654d0fb` | Read-only website/source/writer audit; review [6248346422](https://github.com/simon947161/eco-agent-system/pull/218#pullrequestreview-6248346422) |
| [PR217](https://github.com/simon947161/eco-agent-system/pull/217) | `a4c360f9b5a2699f7739b8dacc44983df9e07f5b` | Asset index, two-track exploration and offline prototype |

PR220's index SHA256 is `caa097df27c6f9c036b1b89bd1df42fc956d3628b1da45f44f17f2b3e20508a4`. Two existing embedded packets are read as fixtures by the new experiment. No environmental acquisition, provider substitution, new scientific results, or old-suite rerun occurred. Preserve ERA5/station/model distinctions, missing values, time/depth support, and P1 null contour increment.

## Reproduce only the disposable model

Use existing Python 3 with its standard library. Obtain PR220's exact `docs/research/four-site-website-p1/index.html` through ordinary authorized repository access into a separate baseline checkout; the script verifies its hash. No installs or browser workaround are needed.

```powershell
python docs/research/unified-resilience-p0/simulate_recovery.py --pr220-index <fixed-PR220-checkout>/docs/research/four-site-website-p1/index.html
python docs/research/unified-resilience-p0/compute_costs.py
python docs/research/unified-resilience-p0/verify_package.py
```

The simulator writes only a bounded temporary directory inside this package's checkout and its evidence JSON. It never runs a collector, publisher, scheduler, system shutdown or network request. The model is an experiment, not an approved browser persistence implementation. The verifier checks package evidence; it is not an extra hardware or science test suite.

All new repository paths must be under `docs/research/unified-resilience-p0/`. Fixed delivery HEAD is recorded externally in the PR body and #219 completion receipt, avoiding a self-referential commit hash. No merge, deploy or next-phase authorization is implied.
