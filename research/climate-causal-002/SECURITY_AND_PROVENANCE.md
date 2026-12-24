# Gate 1 · SAFE_LOAD_VERIFIED within this pinned execution
[Paper v2](https://arxiv.org/abs/2506.07918v2) identifies the
[vdblm repository](https://github.com/vdblm/CausalPFN/tree/b7ed2f1e1d58a83c608d08ced3dee955f0a7c221).
Reviewed 0.1.5 source via Git at b7ed2f1e1d58a83c608d08ced3dee955f0a7c221.
Its default model_path and hf_hub_download filename point to
[vdblm/causalpfn](https://huggingface.co/vdblm/causalpfn/tree/83aad07da1cb077cfda4236878a1b07dc9f72a54),
revision 83aad07da1cb077cfda4236878a1b07dc9f72a54. Matching paper citation and namespace,
not independent cryptographic proof of author identity. HF revision API
LFS and local Get-FileHash agree for causalpfn_v0.pt, 75419490 bytes,
SHA256 4f0f53717f1c62426fe98faa0459d33bc8f9862a87e8484ca3869ca899e7841d.
No safetensors listed. Neither weights nor upstream source redistributed.

Pinned LICENSE is CausalPFN License 1.0 April 2025. Compared to
[Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0.txt) using git diff
--no-index --ignore-space-change. Title differs and application appendix
absent, operative sections 1–9 match. HF card explicitly declares Apache-2.0
but links to the repository license. Both texts permit this local research
use under the same operative grant. Preserve license, attribution, notices
and change statements for any future distribution subject to fresh review.
No reliance on badge or assumption that names are interchangeable.

## Review and execution boundary
- Python 3.14.4 Windows, fresh venv, PyPI wheels only, versions.txt.
  Torch 2.16.0+cpu exceeds README 2.3 minimum and 2.6 fix for
  [GHSA-53q9-r3pm-6pq6](https://github.com/pytorch/pytorch/security/advisories/GHSA-53q9-r3pm-6pq6).
  Checked installed serialization.py force flag and restricted unpickler
  dispatch, _weights_only_unpickler.py global and reduce checks. This does
  not certify every dependency. Current source uses NumPy neighbours,
  no FAISS needed despite older card.
- Static ZIP inspection via pickletools.genops, 20060-byte data.pkl,
  globals rebuild_tensor_v2, FloatStorage and OrderedDict only. No invocation
  during inspection. In default restricted host sandbox (no elevated
  inference), -I -B, fresh interpreter, minimal environment, CPU one thread,
  HF offline, telemetry disabled and Python audit denial of connections,
  DNS, sends, bind and process launch. No download path invoked during fit.
  Python audit hooks are defense in depth, not a native firewall. No packet
  capture or guarantee against hostile native libraries. Acquisition and
  installation were separate online steps. No access to field data.
- secure.py hashes the reviewed clean src export (sorted Python file bytes)
  and same in-memory bytes used for load. Explicit weights_only=True
  plus force flag, cleared extra safe globals, CPU map, no fallback.
  Initial restricted inspection established exact config fingerprint.
  Strict recursive primitive keys/types plus canonical JSON SHA256 locked
  before construction. Only two top-level keys. TabDPT 20 layers, width 384,
  6 heads, 1024 bins, 100 features including T. Reject unexpected config
  key and unsupported object via benign in-memory fixtures at every prepare.
  No pickle fixture execution. 148 contiguous finite CPU float32 tensors.
- Override only CATEEstimator.load_model. Avoid original download and
  unrestricted line 154. InContextModel.load passes in-memory dict to
  models/loading.py, so neither file deserialization branch runs. TabDPT
  load_state_dict strict default plus exact key, dtype and value comparison.
  No upstream edits. Freeze net, eval, no optimizer. Original fit trains
  GradientBoostingRegressor per fold and stores context. No SVD needed,
  no calibration, default retrieval covers both arms. Official predict_cepo
  standardizes by arm, runs transformer and restores outcome scales.
  Compare SHA256 of sorted state names and bytes (including buffers) before
  fit and after estimates and intervals every fold. See smoke.log and model.log.
- Smoke uses official CATEEstimator methods with reviewed loader on 64
  synthetic rows, known +2. First wrapper read internal interval keys and
  raised KeyError. Corrected to public lower_bound/upper_bound then passed.
  No relaxation of loading restrictions. Security evidence is local to
  these files, environment and method. No claims about other checkpoints.
