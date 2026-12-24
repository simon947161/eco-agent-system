# P0 source audit
[NeurIPS 2025 main track](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e3d3db07c1bfb63e1d0b998996de1d12-Abstract-Conference.html)
DOI 10.52202/085713-5184 and [arXiv v2](https://arxiv.org/abs/2506.07918v2)
27 Oct 2025, same title. Paper calibration claims were not replicated.

[Official source](https://github.com/vdblm/CausalPFN/tree/b7ed2f1e1d58a83c608d08ced3dee955f0a7c221)
0.1.5. README advertises Apache-2.0 but LICENSE actually headed CausalPFN
License v1.0 April 2025, sections 2–4 grant copyright and patent rights
with redistribution conditions. Do not assume identical terms or redistribute.
pyproject requires Python ≥3.10, torch ≥2.0 (README ≥2.3), numpy ≥1.24,
scikit-learn ≥1.5.2, tqdm and huggingface_hub.
[Official HF revision](https://huggingface.co/vdblm/causalpfn/tree/83aad07da1cb077cfda4236878a1b07dc9f72a54)
declares apache-2.0 in card metadata, no separate license file listed.
HF API LFS SHA256 for default causalpfn_v0.pt (75419490 bytes)
4f0f53717f1c62426fe98faa0459d33bc8f9862a87e8484ca3869ca899e7841d
is publisher metadata only. No local weight download or checksum.

Static smoke preflight stopped before execution. README calls fit.
src/causalpfn/causal_estimator.py fit stores X,t,y but unconditionally
calls _train_weak_learner (GradientBoostingRegressor.fit line 392).
_predict_cepo uses this stratifier even for small inputs. No neural
parameter update apparent, optional calibration off by default. Auxiliary
training conflicts with #266. Also load_model line 154 explicitly uses
weights_only=False on a pickle checkpoint, no safe tensor version listed.
No unsafe load, training or unofficial bypass. Model NOT_RUN.

Binary 0/1 arms, tabular N×D, vector treatment and outcome. Default
4096 context and 4096 query batching limits, 1024 neighbours per arm,
TabDPT feature budget config max_num_features minus one, SVD above it,
numeric checkpoint limit unverified. CATE contrasts two conditional means.
Interval helper differences sampled potential outcomes then takes interval
bounds per query or after averaging. Neither calibration nor identification
is guaranteed under prior mismatch, small samples or distribution shift.
