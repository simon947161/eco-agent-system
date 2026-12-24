"""Load only reviewed functions from immutable local git objects."""
import ast
import math
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cczps_lite.engine.evidence_layer import derive_evidence_strength

STATE = 'cf91e4a061341bc33d16400bcf4c6a2c2817aa65:cczps_lite/integration/earth_system_coupling/state.py'
DESF = '10e08fa842e00b73baaeafb5090da5ddae505caf:docs/tasks/climateos_desf_001/p1/experiment.py'


def bind(ref, names):
    tree = ast.parse(subprocess.check_output(['git','show',ref]))
    tree.body = [n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))
                 and n.name in names]
    assert {n.name for n in tree.body} == set(names)
    exec(compile(tree,ref,'exec'), globals())


bind(STATE, ['Rejection','need','canonical','digest','covariance_check'])
bind(DESF, ['require','contours'])
strength = derive_evidence_strength({'source':'concept study','strength':'low'})

