# WEB3-TRUST-001 authoritative taskbook snapshot

Source: https://github.com/simon947161/eco-agent-system/issues/208
Snapshot retrieved 2026-12-03 UTC; upstream updated 2026-12-03T07:19:48Z. User explicitly requested execution. This snapshot does not extend permissions.

+# Founder-directed bounded research task — 2026-12-03
Status: QUEUED — awaiting genuine Codex ACK. This issue is the authoritative taskbook and handoff location. Research only; no production deployment or merge.

## Objective
Turn the 2026-12-03 Web3 radar into an evidence-backed adoption roadmap for ClimateOS, ECOChain, CarbonOS, NatureHash, Governance Runtime and GEGG. Prefer mature interoperable standards over speculative blockchain development. Verify every radar claim independently; preliminary leads are not accepted facts.

## P0 — inventory and primary-source verification
Read repository AGENTS.md, current main HEAD, project indexes, relevant existing research/PRs (including CarbonOS #132 and HEAT #187/#204 where accessible). Identify existing ECOChain/NatureHash interfaces and overlapping work; do not rewrite or merge other branches. Record exact baseline SHA and gaps.
Research Web3 infrastructure, RWA/legal title vs token representation, digital identity, privacy, ZKP, governance, Ethereum EIPs and evidence chains. Distinguish publication date, event date, normative status, deployed implementations, interoperability and actual production adoption. Start with W3C VC 2.0, IETF SCITT (verify RFC identifiers/status), SD-JWT, ETSI CB-AdES, CDOP 2.0, CAD Trust 2.0, CER/UNFCCC registries, RATS/EAT/CoRIM, ISO ZKP standards, OpenID agent authorization, Ethereum Glamsterdam/EIPs. Verify reported developments 2026-11-26 to 2026-12-03 and correct unsupported or future claims. Official leads: https://www.cdop.info/ ; https://www.w3.org/groups/wg/vc/activity/ ; https://www.etsi.org/ ; https://datatracker.ietf.org/ ; https://eips.ethereum.org/ ; https://blog.ethereum.org/ ; https://cer.gov.au/ ; https://unfccc.int/ ; https://climateactiondata.org/ . Record exact document URL, version, date, license/access terms, claim, counterevidence, retrieval date and maturity. No invented citations or evidence.

## P1 — three bounded work packages
1. CARBONOS-CDOP-001: map existing CarbonOS fields to CDOP/CAD Trust and authoritative registry semantics; mark unmapped fields, provenance, permissions, legal status and double-counting risks. No real registry writes or credentials.
2. ECOCHAIN-EVIDENCE-002: compare signatures, transparency receipts, content hashes, VC, selective disclosure, ZKP and TEE with a conventional signed append-only log baseline. Define threat model (sensor errors, tampering, replay, revocation, key rotation, correlation/privacy leaks, untrusted input, availability); distinguish authenticity from physical truth. If existing tooling permits, create a small offline synthetic demonstrator with deterministic verification and negative tests (changed input, invalid signature, replay or explicitly scoped limitation). Do not invent cryptography or claim standards conformance without tests. Compare cost and complexity; recommend adopt/pilot/watch/reject.
3. GEGG-VERIFIED-SERVICE-001: map verified HEAT–001 outputs to a synthetic industrial energy assessment evidence package (inputs, units, assumptions, model version, result, uncertainty, provenance, signer and verification). Mark real engineering and customer willingness-to-pay as unverified; estimate incremental cost with assumptions and identify minimum viable service. No customer contact, pricing commitments or paid services.
P2 watch only: GOV-RUNTIME-AUTH-001 and NATUREHASH-TEE-001, Ethereum governance/EIPs, advanced ZKP, RWA tokenization. No production chain, wallet, token issuance, smart contract deployment, paid API, external contact, secrets or personal/client/Council data. Use public or synthetic inputs only. No modification of HEAT frozen contract or unrelated projects.

## Deliverables
Use independent branch research/web3-trust-001-20261203 and proposed directory docs/research/web3-trust-001/ (adapt to repo conventions and explain deviations).
- TASKBOOK.md (snapshot referencing this issue), README.md, REPORT_ZH.md and REPORT_EN.md
- EVIDENCE_REGISTER.csv, MATURITY_MATRIX.csv, CARBONOS_FIELD_MAPPING.csv
- THREAT_MODEL.md, SYNTHETIC_CASE.md, reproducible demo/tests if feasible, EXECUTION_RECEIPT.md (commands, actual outputs, baseline and artifact hashes, failures and NOT_RUN reasons)
- FOUNDER_BRIEF_ZH.md (one-page actionable decisions, costs, risks, blockers, next gate) and CRP_HANDOFF.md (knowledge, ideas, wishes, reasoning, decisions, unresolved questions, next actions, project tags).
Keep research facts, hypotheses, synthetic results, and production claims distinct. Cite original evidence and disclose unavailable sources. Do not imply actual registry integration, customer validation, or standards conformance.

## Execution protocol / acceptance
First post a genuine ACK comment on this issue with execution environment, UTC timestamp, baseline SHA, scope and planned branch. If issue write permission is unavailable, report blocker to Founder rather than simulate ACK. Execute actual research and tests, open independent Draft PR against main, link this issue without auto-closing, record fixed remote HEAD SHA, changed paths, exact test commands/results, sources, limitations and Founder approval gates in final issue comment. Include direct PR and report links plus explicit status READY_FOR_INDEPENDENT_REVIEW or BLOCKED/PARTIAL. Do not merge, close issue, self-approve, or fabricate delivery. Reviewer ChatGPT will independently read GitHub and validate fixed SHA; Founder approval required for any next-phase implementation, spending, deployment or external engagement.
