# P0 · #255 conditional acceptance retained

Base 5cb65a75bb4a2b4eb8beca3c2d9deb32cc8f9ed4 unchanged. Reviewed 21 inherited additions against [acceptance](https://github.com/simon947161/eco-agent-system/issues/253#issuecomment-8030141307) and first-round work in this session.

Files | finding | disposition
---|---|---
dog.py, events.json, example.json, README.md | gap 4 gives 2 bouts and 15 net seconds. Same ID dedupes, conflicting ID fails, distinct IDs can inflate counts even if minutes union correctly. UTC days ignore local midnight. No accepted bark may include unknowns or empty observation | VERIFIED SYNTHETIC only. Preserve provenance IDs and separate missing windows
eco.py, eco.txt, SCHEMA.md, VALIDATION.md, DEPENDENCY_REUSE_MAP.md | fixture replay and perturbation of held-out site's training period unchanged. Synthetic endpoint shares structure | VERIFIED SYNTHETIC, P2 HOLD
test_signal.py, tests.txt | previous.txt 9 original, review.txt 6 additional tests including CLI comparisons | local exit 0
replicate.py, reproduction.txt, SOURCE_REGISTER.md | new direct access and independent decoding below. Prior HOLDs on rights remain | PARTIAL
BRIEF_ZH.md, CHILD_EXPLORER_CONCEPT.md, CRP.md, EXECUTION_RECEIPT.md, GENERAL_RESEARCH_NOTE.md, HANDOFF_TO_CHATGPT.md, NEXT_SESSION.md | retain scope, provenance, humane boundaries and review gates. No new canonical anchor evident on unchanged main | child design carried forward, charter unchanged

2026-12-24 Windows Python 3.14.4 CPU. In ../eco-signal-001 ran python -B -m unittest -v and python -B replicate.py ../../../fig002.mat (matched prior log). In this directory ran python -B -m unittest -v before P1 and python -B panels.py ../../../fig002.mat. All exit 0.

Oren et al. [Zenodo 12721811](https://zenodo.org/records/12721811), metadata API cc-by-4.0, [terms](https://creativecommons.org/licenses/by/4.0/). Invoke-WebRequest [Fig_3.mat](https://zenodo.org/records/12721811/files/Fig_3.mat) HTTP 200, 3949 bytes, hashes in panels.txt. No redistribution. New summaries by name-based recursive traversal independent of fixed offsets. F/H/J each 4 row-normalized classes, equal-class diagonal mean (sum/4). G/I/K are distributions of data and shuffle values, difference of sums /400 per pair, I reversed. Deltas +9.245, +6.1825, −0.3475. H/I coincide, F/G and J/K differ by +1.45193878 and −4.93541667. Row counts absent, so cannot recover pooled accuracy. Biological contrasts, repeat independence, correspondence and original weighting not established from these fields. No significance, semantics or independent reviewer sign-off.
