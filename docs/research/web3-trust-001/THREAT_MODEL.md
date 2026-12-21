# ECOCHAIN-EVIDENCE-002 threat model and architecture decision

Scope: offline synthetic envelopes outside all production modules. Integrity of bytes, accountable issuer assertions, explicit review state and retained history. Not physical sensor correctness, engineering certification, carbon title, or trustless consensus.

## Actors, assets and trust boundaries

Assets: source bytes, units/time/boundary metadata, input/model/version digests, result, review decision, signer key binding, sequence/checkpoint and private location/operating data. Actors: mistaken sensor/operator, compromised issuer, malicious log operator, verifier with stale policy, offline reviewer. Boundaries: source→admission; model→result; result→signer; signer→log; checkpoint→independent reviewer; reviewer→release. A signature cannot bypass admission or release gates.

| Threat | Baseline control and actual test | Residual risk / next gate |
|---|---|---|
| Sensor error or fabricated measurement | Preserve operator, calibration, measurement method, uncertainty and source. Test deliberately accepts an authenticated false physical assertion while returning NOT_ESTABLISHED | Cryptography cannot fix bad sensors; qualified verification and independent observation required |
| Changed input/result/unit/assumption | Sign narrow canonical bytes with native Ed25519; input change and invalid-signature tests reject | Public test seeds intentionally offer zero adversarial protection; real PKI/key custody not implemented |
| Replay | Event id uniqueness and signed sequence/previous digest; append replay and signed duplicate tests reject | Persistent replay state not implemented outside this local log; expiry/challenge freshness requires a real protocol |
| Reorder/delete/truncate | Linked envelope digests and externally retained signed size/head; permutation, deletion and tail truncation tests reject | Tail deletion is undetectable if verifier has no prior/pinned checkpoint; log/witness collusion or rollback not solved |
| Equivocation/fork | Demonstration test proves two separately signed forks both verify locally | Gossip, independent witnesses or transparency consistency proofs needed. Mock second key is not independent governance |
| Revocation/key rotation | Two pinned test keys and a verifier-supplied mock current revoked set; unknown/wrong/revoked-key tests | No dated revocation authority, historical validation, trusted timestamps, recovery, key certification or automatic trust of new keys |
| Privacy/correlation | Keep raw sensitive data off public chains; minimal public references and permission labels. CDOP marks owner account private | Bare hashes of low-entropy inputs leak via guessing; even SD/ZKP outputs and timing can correlate. Encryption/access control, salted commitments where appropriate and minimization need separate design |
| Untrusted input | Narrow ASCII/safe-integer subset rejects floats/nonfinite values; max100log entries | Not JCS/JSON Schema conformance or parser fuzzing; arbitrary raw JSON duplicate-key parsing, DoS and deserialization hardening are explicitly unimplemented |
| Availability | Local retained artefacts, manifest and exact reproduction instructions | Hashes/signatures do not store content. Backups, restore drill, retention policy, independent replicas and uptime untested |
| Misleading authority/title | Keep candidate/issuance/title/science states separate; promotion negative tests | A valid credential is only an issuer claim; authoritative registry and professional scope still govern |

## Compare against conventional baseline

| Architecture | What it adds | What it does not add | Incremental complexity / recommendation |
|---|---|---|---|
| Existing Bondo local hash log | Stable local event linkage, source/review fields | No issuer signatures, independent witness or physical truth | Reuse contracts; ADOPT current traceability concepts, do not relabel as blockchain |
| Signed append-only log + retained checkpoints | Issuer authentication, mutation detection, offline audit | Cannot stop authorized lies, forks without witnesses, stolen keys or lost data | Low relative implementation cost; ADOPT as design baseline; current implementation is synthetic research only |
| SCITT/COSE receipt service | Standardized statement/receipt and verifiable structure interfaces [SCITT,RECEIPTS] | No carbon validation or universal evidence truth | Medium/high: COSE/CBOR, identity/policy, proof, witness and interoperability work; PILOT only after profile agreed |
| VC2.0 + established securing mechanism | Portable issuer/subject claims, holder/verifier lifecycle [VC] | Not universal issuer trust, not authorization or physical validation | Medium: trust list/status, schema, exchange testing; PILOT a bounded evidence credential |
| SD-JWT | Selectively reveal committed claims [SDJWT] | Not arbitrary predicates or strong cross-presentation unlinkability | Medium: holder binding/freshness/disclosure policies; PILOT only with defined private field need |
| BBS / general ZKP | Derived/selective or relation proofs depending on scheme [BBS,ISOZKP] | Does not validate sensors, legal rights or undisclosed assumptions | High: circuit/cryptosuite/security audits and correlation tests; WATCH; no cryptographic experiments here |
| TEE/RATS/EAT/CoRIM | Attested execution posture against reference values [RATS,EAT,CORIM] | Not external measurement truth, correct model or no side channels | High: hardware roots, endorsers, revocation, freshness and measurement profile; NATUREHASH-TEE watch only |
| Public blockchain/token | Shared ordered commitments and independent consensus under its own trust model | Not source availability, confidentiality, registry title or model validity | High/variable gas and operations; reject deployment/token issuance in current phase; consider future hash anchoring only if multi-party need demonstrated |

Recommendation is this research team's proposal, not Founder approval. No production capability or standards conformance follows from successful local tests. EIP governance is a separate network/client process, not a substitute for ClimateOS human release policy [ETHGOV]. Sources resolve in EVIDENCE_REGISTER.csv.
