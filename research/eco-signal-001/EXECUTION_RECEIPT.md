# Execution receipt • 2026-12-24 UTC

[ACK 07:32:23](https://github.com/simon947161/eco-agent-system/issues/253#issuecomment-8025101048) after preflight. Start 07:32:09, evidence checkpoint 07:38:30, deadline 11:32:09. Final UTC and immutable SHA in #253 delivery comment and PR to avoid self-reference. Codex GPT-6, Windows CPU (12 logical available), Python 3.14.4 stdlib, single process per computation. A$0 incremental, no training/GPU. Origin https://github.com/simon947161/eco-agent-system.git, main 5b595995bd49403b403b420ef7e26fa664353e89, isolated sparse clone research/eco-signal-001. AREP 01–14 normalized body Git blob d3333968a4880800306a013fc0b79af9232aa030. #248/#249 reviewed, #252 delivered before start. No edits there.

Commands in this directory and captured artifacts

- python -B -m unittest -v → tests.txt, 9 passed exit 0 after fixture correction described in VALIDATION.md. Local only.
- python -B dog.py events.json 5 → example.json
- python -B eco.py → eco.txt
- python -B replicate.py ../../../Fig_3.mat → reproduction.txt

## VERIFIED figure-data reanalysis • PARTIAL replication

Oren et al., Code & Data for “Vocal labeling of others by nonhuman primates”, [Zenodo 12721811](https://doi.org/10.5281/zenodo.12721811), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Obtained only [Fig_3.mat](https://zenodo.org/records/12721811/files/Fig_3.mat) with Invoke-WebRequest to a file outside git. 3949 bytes, upstream and local MD5 a8003082efc09e16f8bfb32a6585e6c6. SHA-256 in log and parser. Changes consist of new aggregate statistics only. No original data redistributed or upstream code executed.

Decompressed MATLAB v5 scalar struct using fixed offsets gated by exact hash. F/H/J are 4×4 matrices with each row summing to 100. Compute unweighted diagonal mean and compare descriptively to the neighboring G/I/K data mean. Read actual field names because I stores shuffle first. Subtract mean of all 400 shuffle entries from mean of all 400 data entries per panel. No assumption of independent animals or paired draws. H/I agree numerically. F/G differ by +1.4519 and J/K by −4.9354. Weighting, aggregation and panel correspondence need author-method verification, no error diagnosis or inference of significance. This reproduces figure-level summaries only. No original model fit, behavior test or semantic replication.

Preferred alternatives failed admission as documented in SOURCE_REGISTER.md. Checks do not extend to hidden license exceptions, full paper reproduction, production compatibility or CI. No private data, audio, paid services, operational actions, merge or deployment.
