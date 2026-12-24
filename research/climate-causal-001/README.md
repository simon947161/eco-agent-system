# CLIMATE-CAUSAL-001 · PARTIAL
Read BRIEF_ZH.md and SCIENCE_REPORT.md. No pretrained estimates.
From this directory, CPython 3.14.4, standard library only, UTF-8 shell.
Run without network in a scratch copy to preserve original timing evidence.

    python -B experiment.py P1 > P1.json
    python -B experiment.py P2 > P2.json
    python -B summary.py
    python -B -m unittest -v

Summary columns are three-seed means of ATE, signed error, absolute error,
then PEHE for raw/OLS or approximate width for AIPW. Ignore residual for P1
(JSON null). Only timings vary. Verify SHA256SUMS against LF Git blobs
before regenerating. No package install, GPU or input files required.
