# WEB3-TRUST-001 actual execution receipt

Status: **READY_FOR_INDEPENDENT_REVIEW**. Approval/scientific/production state: NOT_GRANTED. Date2026-12-03 UTC. Authority [Issue208](https://github.com/simon947161/eco-agent-system/issues/208); genuine [ACK7371529644](https://github.com/simon947161/eco-agent-system/issues/208#issuecomment-7371529644).

## Baseline and environment

Remote main fetched via `git fetch origin main` to FETCH_HEAD. Exact baseline `9eb7577e145e76161f9f1cd8509348b19c2904cc`. This single-branch checkout has no origin/main ref: initial `rev-parse origin/main` failed, corrected by resolving actual successful fetch's FETCH_HEAD. Clean starting worktree, new `research/web3-trust-001-20261203` based directly on that SHA, not prior local research. Execution: Windows PowerShell workspace; Python3.14 stdlib; Nodev24.18.0 nativecrypto. Python3.12+openpyxl used only to read the public CAD XLSX. No dependencies installed. Final immutable remote HEAD/PR/report URLs are registered in Issue208 to avoid self-referential commit hashes.

RootAGENTS and mandatoryREADME/ROADMAP/CONTRIBUTING/project-principles read; no nestedAGENTS. Reviewed main architecture/mission-control/v2 indexes, Bondo log and governance module, CarbonOSPR132 index/schema, HEATPR187 contract, PR179 passport/ledger and Issue204. No unrelated branch imported. Changes limited to docs/research/README.md and docs/research/web3-trust-001/. Existing test-generated output bytes remained unchanged; worktree/path diff checked before commit.

Switching from the earlier research branch to main exposed old untracked physics screenshot/node_modules scratch files that had been ignored there. They were preserved and excluded from staging; no cleanup or unrelated removal performed. New research text is normalized toLF, with directory .gitattributes, so byte manifests survive Windows checkout.

## Source receipts

| Source | Fixed reference / actual access |
|---|---|
| CarbonOSPR132 | OPEN Draft, `2ec66ae41ae2e1d4a0f1aaa92aa98c9f0ff4c5b0`; ENTITY_SCHEMA Git blob9a32e0bf1fe6665cc1e1589c962320e42dca062e; INDEX bloba01164c0a975e9a17c72547bd211b4ae067900d9 |
| HEATPR187 | OPEN Draft, `10f739581eb03d0cac71b6a1e35c182a8be4e7a1`; actual path l2_repair_p0/L2_REVISED_EXECUTION_CONTRACT_DRAFT.md, read-only; not authorized for computation |
| HEATPR179 | OPEN Draft, `5a2039a2753142b2eb17665da2dba6c4a8648b14`; passport blobc82d02cf402f5c2a84a1101df586c1c8632c8a8f; ledger blob170512b99309d2421dd0e50be03632f65a22ac9e |
| HEATledger byte linkage | Local copied text restored to source finalLF; SHA2567fecb9a2e5d94dee1b173fffebecffd417cbd5ca418102ecf478058dfa888c04 matches passport. No solver execution; original branch untouched |
| CDOP | GitHub tagv2.0.0, three selectedschema files+MITLICENSE; each retained byte SHA in manifest. Release tag pinned, not mutablemain; upstream tag commit SHA not independently resolved, blob IDs in source-metadata.json |
| CAD | Official directly linked `CAD-Trust-Data-Dictionary-v2.0.2-27Jan.xlsx`;HTTP200;1160335bytes;SHA256d4e001252bcf68afac338a0780f3bc8082a77a5fbf65dd43ff1c1d53fa557feb.6sheets;246 field identifier/type rows indexed read-only. Full workbook retained ignored, not republished |
| Web standards |27entries in EVIDENCE_REGISTER; primary body/metadata/search visibility distinguished. RetrievedUTCdate2026-12-03; per-source instant not captured. No claim of retaining exact source web bytes/hash or paid fulltext |

## Actual commands and outcomes

Executed commands with exact start timestamps, exit codes and captured output are in [results/execution-runs.json](results/execution-runs.json).

| Command | Actual result |
|---|---|
| `python docs/research/web3-trust-001/build_registers.py` | exit0;27source rows;40mapping rows; all nonempty selected targets found in retainedCDOP/CAD field sets |
| `node docs/research/web3-trust-001/demo/run.mjs` | exit0;SYNTHETIC_VERIFIED, one event;33.333333333/133.333333333/80/53.333333333kWh;physical_truth NOT_ESTABLISHED;zero chain/network calls in demo |
| `node --test docs/research/web3-trust-001/demo/test.mjs` | exit0;20passed,0failed,0skipped. Includes negative tests and explicit limitation tests, not20 claims of production security |
| `python -m unittest tests.test_bondo_passport_ledger tests.test_governance_decision_support -v` | exit0;15passed. Existing contract/governance boundaries exercised, no production implementation altered |
| `python docs/research/web3-trust-001/verify_package.py` | Byte-manifest, all32source fields+8gaps, archived P1 hash and byte-identical synthetic replay checks; actual captured final output in results/package-verification.txt |
| `git diff --check` | Whitespace/path check before commit; no old frozen HEAT/CarbonOS files modified |

## Failures and changes of approach

1. Sandbox shell initially could not resolvegithub.com; approved network fetch succeeded. This was network access configuration, not a denial bypass. No repeated denied action.
2. origin/main absent in single-branch checkout; FETCH_HEAD used after successful explicit main fetch.
3. PR204 returned404; Issue204 exists and was read. A guessed HEAT contract path404 corrected from actual PR changed-file list. CDOP tagVERSION and docs/SCHEMA_DESCRIPTIONS paths returned404; no claim those tag files exist. README onmain is explicitly documentary context, not release-pinnedschema.
4. Web tool couldn't render binary CAD dictionary; its known official directURL downloaded once withHTTP200, signature/size checked; read locally, no login or access restriction bypass. Someweb root URLs were inaccessible; exact linked articles and GitHub plugin reads were available. These tool failures are not evidence content does not exist.
5. Python3.12 cryptography module absent; noinstall attempted. Used already-installed Node native Ed25519, withRFC8032known-answer test. Live Node docs showedv26.14.0 vs localv24.18.0; local executed tests determine runtime claim.
6. HEAT ledger text copy initially had extra trailingLF from patch creation; corrected only the new research copy to source bytes; digest now matches. Original HEAT sources unchanged.
7. ISO fulltext is paid/notread; no purchase or inferred clause compliance. No AAuth meeting decisions or current weekly Ethereum mainnet activation verified. Existing NatureHash executable interface not found on inspected main.

## NOT_RUN and retained gates

No whole-repository suite/CIpass claim; targeted15tests are separate from20newNode tests. No CDOPfullpayload validation, CADadapter integration, VC/COSE/SCITTconformance suite, wallets, public transparency submission, production keys/PKI, ZKPcircuits orTEEhardware. No registry credentials/writes/realcredit mapping, realindustrialdata, Council/client/personaldata, customercontact, willingness-to-pay test, tariffquote, purchase, HEATannual/L2/P2/CFD solver, contractchange, deployment, merge orselfapproval.

Raw public source consumption does not imply rights to republish registry data. Synthetic success does not establish physical truth, actual engineering readiness or asset title. CarbonOSD3DATA_NOT_READY/P1-APENDING and HEATL2INCONCLUSIVE remain unchanged. Next implementation, spending, external contact and deployment require Founder approval after independent review. Issue208 stays open.
