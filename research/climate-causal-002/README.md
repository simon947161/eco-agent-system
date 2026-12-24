# CLIMATE-CAUSAL-002 · Draft research
Read BRIEF_ZH.md, SECURITY_AND_PROVENANCE.md and SCIENCE_REPORT.md.
All paths below relative to this folder in a scratch checkout. CPython
3.14.4, UTF-8, no network needed. Verify originals before writing any output.

    python -I -B verify.py
    python -I -B physics.py
    python -B -m unittest -v
    python -I -B compare.py > replay.jsonl
    python -I -B verify.py replay.jsonl
    python -I -B summary.py

Above replay needs standard library only, marks PFN NOT_RUN. Use a separate
scratch directory for new outputs. For an authorized full offline check
only with the same audited isolation and already acquired lawful artifacts,
use a clean isolated venv with versions.txt (offline pip install --no-index
--only-binary=:all: --find-links WHEELS -r versions.txt). SRC is the src
directory from a clean git archive of pinned upstream src/causalpfn, LF,
without caches. WEIGHT is the original local causalpfn_v0.pt. Never use
the upstream unrestricted loader. Stop if any precondition fails.

    python -I -B secure.py SRC WEIGHT
    python -I -B compare.py SRC WEIGHT > full.jsonl
    python -I -B verify.py full.jsonl

No dependency installation or fetching by these scripts. Exact platform
preferred, tolerance 1e-9 excluding times, numerical variation possible.
Results row order is case then seed. oracle.effects order ΔS, ΔQ, ΔET, ΔD.
arm_counts ordered by held-out parity then sorted X then training T=0,1.
Summary lines per method show ATE, bias, MAE, PEHE, width, failed ATE count,
outside dose CATE count and capacity CATE count. Dashes mean inapplicable,
AIPW has no CATE (count placeholders zero). complete 0 means no supported
cell fit. Times in seconds, per-run totals exclude setup. No data required.
