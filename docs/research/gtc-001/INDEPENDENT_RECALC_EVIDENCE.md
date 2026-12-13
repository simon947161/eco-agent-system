# Independent offline re-run evidence (Codex, separate retrieval/run directory)

This is execution evidence from a fresh directory populated by reading immutable GitHub PR #233 HEAD `c77e38bf4944e63f735647a7e340ebf8d94a9f68`. It is separate from ChatGPT's prior static review; ChatGPT did not execute code.

## Integrity and reproduction

- P0-A raw archive SHA-256: `dff62ac6fa7e088e5d5ea970479cf7a3aba92d696c29ba6c237f9c13c5cb8e62`; 10,662 bytes.
- Independent run: `python benchmark_era5_baselines.py --input input.json.gz`; 4 sites ×126 date keys; all 24 pooled metric values/CSV bytes equal frozen outputs.
- `python gtc_validation.py`: 96 per-site rows; 100 null cells; date axes contiguous; ET0 caveat retained. Output logs: `independent_baseline.log`, `independent_audit.log`.
- NASA POWER source gzip SHA-256: loess `8bfe1109e29872200d96ad0323ac7c2e1b201331e1f3858d6d3e2493f95ff2e9` (279,071 bytes); MDB `4e24a284704d0a2681cf32f866e62cbee09dc48cd1a5449597b9986787ac0dd1` (310,651 bytes).
- `python gtc_teleconnection.py --offline`: no network; 540 monthly pairs; all 13 lag stats reproduced. The corrected code now aligns each target series at `i+lag` in both observed and permuted maximum-statistic calculations.

## Statistical correction

The prior implementation compared observed lagged statistics to a null whose shifted series was aligned only at lag zero. That family-wise p-value **0.0667 is withdrawn**. Corrected max-|log(RR)| test: 44 non-zero whole-year shifts, p=`0.3556`. Observed Lag 0 RR=`0.9705`; Lag +2 RR=`1.4987`. The +2 local peak is exploratory and not statistically confirmed across searched lags.

## Independent product

NOAA PSL GPCP V2.3 subset was independently fetched for the identical fixed boxes and evaluated offline. See `GPCP_REPLICATION.md`. Same-month RR `1.1353`, lag +2 RR `1.3464`, 42-shift corrected family p `0.8605`. This is a distinct satellite-gauge product, not a fully independent observation network; its construction uses satellite/gauge inputs and shares broad upstream Earth-observation dependencies.

Remaining: no ENSO/IOD/SAM covariate conditioning, formal low-frequency common-driver null or true out-of-sample forecast; 42/44 shift p-value granularity remains coarse.
