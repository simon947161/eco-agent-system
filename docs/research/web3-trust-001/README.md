# WEB3-TRUST-001

Status: **READY_FOR_INDEPENDENT_REVIEW**; no self-approval, merge or production deployment. Authority: [Issue208](https://github.com/simon947161/eco-agent-system/issues/208). Genuine [Codex ACK](https://github.com/simon947161/eco-agent-system/issues/208#issuecomment-7371529644).

Main baseline `9eb7577e145e76161f9f1cd8509348b19c2904cc`. Independent branch `research/web3-trust-001-20261203`. Proposed directory used exactly as taskbook. This research doesn't merge/rewrite CarbonOS or HEAT branches.

| Deliverable | Entry |
|---|---|
| Founder decision | [中文一页简报](FOUNDER_BRIEF_ZH.md) |
| Research | [中文报告](REPORT_ZH.md) / [English report](REPORT_EN.md) |
| Scope | [Complete taskbook snapshot](TASKBOOK.md) |
| Primary sources / maturity | [Evidence register](EVIDENCE_REGISTER.csv) / [maturity](MATURITY_MATRIX.csv) |
| CarbonOS | [40-row field mapping](CARBONOS_FIELD_MAPPING.csv) / [path-check result](results/mapping-check.json) |
| Evidence architecture | [Threat model and comparison](THREAT_MODEL.md) |
| Energy service research | [Synthetic case](SYNTHETIC_CASE.md) / [actual package](results/synthetic-evidence.json) |
| Verification | [Execution receipt](EXECUTION_RECEIPT.md) / [runs](results/execution-runs.json) |
| Continuity | [CRP handoff](CRP_HANDOFF.md) |

## Reproduce offline

Existing Node v24.18.0 and Python3.14 stdlib suffice for committed registers/demo/tests. No installation, network, wallet, proprietary solver or real signing credentials needed. All keys are globally public RFC8032 vectors and MUST NOT secure production data. Authoritative upstream files are snapshots; no online dereferencing in tests.

```text
python docs/research/web3-trust-001/build_registers.py
node docs/research/web3-trust-001/demo/run.mjs
node --test docs/research/web3-trust-001/demo/test.mjs
python -m unittest tests.test_bondo_passport_ledger tests.test_governance_decision_support -v
python docs/research/web3-trust-001/verify_package.py
```

Full standards conformance/interoperability is NOT_RUN. Selected-field checks don't validate complete registry payloads. The signature log is not a SCITT/VC/CB-AdES/TEE or blockchain implementation. No real registry, legal title, issued credit, engineer identity or environmental truth is established.

## Source retention

MIT CDOP v2.0.0 schemas and licence retained in upstream/. Public repository CarbonOS schema and HEAT SYNTHETIC passport/ledger retained in inputs/ with fixed source provenance in the receipt. CAD workbook downloaded once to ignored runtime_data for read-only inspection; full workbook is not redistributed. inputs/cad-field-index.json retains field identifiers and source SHA only. Public web standards are linked and paraphrased, no paywall bypass or full ISO/ETSI document republication. Web retrieval dates known; exact per-source retrieval instants not recorded. Final immutable remote SHA/PR/report links belong in Issue208 final receipt rather than a self-referential commit.
