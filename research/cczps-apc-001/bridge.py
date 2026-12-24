"""Load the pinned local kernels from Git without checking out frozen PRs."""
import ast
from functools import lru_cache
from pathlib import Path
import subprocess
import sys
import types

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cczps_lite.engine.evidence_layer import derive_evidence_strength

LAB = 'cf91e4a061341bc33d16400bcf4c6a2c2817aa65:cczps_lite/integration/earth_system_coupling/'
DESF = '10e08fa842e00b73baaeafb5090da5ddae505caf:docs/tasks/climateos_desf_001/p1/experiment.py'
P1 = 'f6d8ae7cf3ca6ed165355d3689d446b4925e6509:research/cczps-amoc-001/physics.py'
runtime = types.ModuleType('_apc_pins')
sys.modules[runtime.__name__] = runtime


def extract(ref, names=None):
    source = subprocess.check_output(['git', 'show', ref], cwd=ROOT)
    tree = ast.parse(source)
    if names is not None:
        tree.body = [node for node in tree.body if
                     isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names
                     or isinstance(node, ast.Assign) and node.targets[0].id in names
                     or isinstance(node, ast.ImportFrom) and node.module == 'datetime']
    exec(compile(tree, ref, 'exec'), vars(runtime))
    if names and not set(names) <= vars(runtime).keys():
        raise ImportError(ref)


extract(LAB+'__init__.py')
extract(LAB+'state.py')
extract(LAB+'models.py', 'LV RD CP STRATEGIES saturation time_window default_config validate_config field initial_state Component Atmosphere Surface mapped_step advance'.split())
extract(LAB+'ports.py', ['ModelPort'])
extract(DESF, ['require','values','diagnostic','contours'])
extract(P1, ['scalar'])
runtime.isfinite = runtime.math.isfinite
# The isolated fast domain has no global observations or seasonal context.
runtime.context_state = lambda: (runtime.State(), {}, [])


@lru_cache(maxsize=1)
def background():
    m = runtime
    c = m.default_config()
    state = m.initial_state(c)
    old = m.values(state)
    port = m.ModelPort(m.Surface()).initialize(state, c)
    port.exchange = m.Atmosphere().fluxes(old, c, old, c['dt_s'])
    proposal = port.step(c['dt_s'])['proposal']['water']
    ledger = m.advance(state, c, 'two_way')
    committed = m.values(state)['water']
    m.require(max(abs(a-b) for a,b in zip(proposal,committed)) < .1, 'PORT_DRIFT')
    field = m.diagnostic('S05', state)
    return dict(state_hash=state.hash(), proposed=proposal, water=committed,
                closure=ledger, diagnostic=field, offset=-.04*sum(field)/len(field),
                quality=derive_evidence_strength({'source':'concept study','strength':'low'}))
