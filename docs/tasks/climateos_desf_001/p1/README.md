# DESF–001 P1 · synthetic field verification
2026-12-08 Australia/Sydney · **P1_NUMERICAL_VERIFICATION_PASS / SCIENCE_PENDING**

36 registered cases (12 scenarios ×4/8/16 cells) completed once. Reused the fixed PR152/155 Field, State, ModelPort, CoupledPorts and typed graph. All data are constructed synthetic fixtures. No real-data initializer, empirical validation, forecast scoring or P2 execution.

**中文入口：[Founder 简报](FOUNDER_BRIEF_ZH.md)。** 本次通过的是预注册合成条件下的数值与契约检查，不是现实生态有效性或预测技巧验证。

| Read | Purpose |
|---|---|
| [Preregistration](PREREGISTRATION.md) · [protocol](protocol.json) | Equations, boundary, 12 cases, resolutions, tolerances and stop rules frozen before computation |
| [Actual results](RESULTS.md) | Residuals, convergence, counterexamples, uncertainty and limitations |
| [Execution receipt](EXECUTION_RECEIPT.md) | Commands, resource evidence, failure handling and reproduction |
| [Conversation Radar](CRP_HANDOFF.md) | Knowledge, ideas, decisions, risks, open questions and next gates |
| [Metrics](evidence/metrics.json) · [case table](evidence/cases.csv) · [supervisor log](evidence/run_summary.json) | Readable actual outputs |
| [Original run logs ZIP](evidence/run_logs.zip) | 75 byte-preserved files: 36 worker JSON stdout, 36 empty stderr files and 3 supervisor records |
| [Manifest](evidence/manifest.json) · [package validation](evidence/package_validation.json) | All published file hashes and offline checks |

Pre-computation commit: [`0a55fc1f2c13878e6338e8ee4512194931b737ed`](https://github.com/simon947161/eco-agent-system/commit/0a55fc1f2c13878e6338e8ee4512194931b737ed). [Registration/readback timing](evidence/registration.json).
P0 remains [PR211 at c1e762091e46227af7a1857abaa22239dbde5e7c](https://github.com/simon947161/eco-agent-system/tree/c1e762091e46227af7a1857abaa22239dbde5e7c/docs/tasks/climateos_desf_001). Runtime source remains [PR155 at a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30](https://github.com/simon947161/eco-agent-system/tree/a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30/cczps_lite/integration). This branch adds only the P1 package; neither source tree is copied or modified.

No merge, deployment, paid API/cloud/GPU use or real-site recommendation. PR187 and other frozen gates remain. A$0 incremental paid expenditure.
