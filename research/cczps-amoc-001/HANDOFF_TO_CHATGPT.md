# Independent review requested • #252

Use the full remote head in the Issue receipt. Diff against 5b595995bd49403b403b420ef7e26fa664353e89. Only research/cczps-amoc-001 is in scope. Review protocol history before outcome files. Follow README on a disposable review worktree with pinned objects. Recompute CSV and compare numeric values and digests, excluding timing and Git metadata. For direct replay use the following in this directory.

~~~python
import json
from physics import sweep
from decision import benchmark
from reuse import digest
with open('results/summary.json') as f:
    files=json.load(f)['files']
for name,rows in zip(('physics','metrics','possibilities','policies'),(*sweep(lambda:None),*benchmark())):
    assert digest(rows)==files[name+'.csv']['digest']
~~~

Check true basin vs finite hit, paired conservation, design/holdout isolation, abstention accounting, unit-price regret and zero action separation. Review whether single-family stress coverage is adequate before any P2. Receipt status is pending independent acceptance. Original SI and exact Morr outputs unavailable in v1. No empirical, four-model or policy certification. Founder decides further scope.
