# CCZPS–AMOC–001 | P1 research only

[Mandate](https://github.com/simon947161/eco-agent-system/issues/252) · [ACK](https://github.com/simon947161/eco-agent-system/issues/252#issuecomment-8024841778) · [中文简报](BRIEF_ZH.md) · [Review](HANDOFF_TO_CHATGPT.md)

From the existing repository, fetch missing local objects only. Check both hashes in [reuse map](DEPENDENCY_REUSE_MAP.md) if a PR has moved. No install, accounts, GPU, collection or publication. Python 3.14.4 standard library, Git. Commands overwrite generated research files locally, including elapsed times and source revision metadata. Run in a clean review worktree.

~~~sh
git fetch origin refs/pull/152/head refs/pull/212/head
cd research/cczps-amoc-001
python -B run.py
python -B stretch.py
python -B audit.py
python -B -m unittest -v
~~~

P0 sources and semantics are in SOURCE_REGISTER and METRIC_COMPATIBILITY_MATRIX. P1 uses [locked hypotheses](HYPOTHESIS_AND_FALSIFICATION_PLAN.md), [verification](VERIFICATION.md) and [decision results](DECISION_BENCHMARK.md). Results directory is the data contract. CSV blank = missing, never zero. All local numerical quantities dimensionless. physics.csv and refinement.csv are SYNTHETIC except model=box (REFERENCE_MODEL_ONLY). Reference uses symmetric reservoir anomalies with no SI units. T, timestep and tolerance for refinement live in refinement.json. P and ramp on scalar rows are inert placeholders. summary.json digests cover canonical in-memory rows before CSV formatting. The physical and decision tables join conceptually by model family, never by equating a box salinity with a synthetic shock. No observed validation or operational use.
