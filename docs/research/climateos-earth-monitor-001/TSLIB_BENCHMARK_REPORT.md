# Time-Series-Library benchmark report

## Reproducible baseline actually computed

Input: existing four-site archived Open-Meteo/Copernicus ERA5 daily payload, SHA-256 `dff62ac6fa7e088e5d5ea970479cf7a3aba92d696c29ba6c237f9c13c5cb8e62`, 126 days/site, actual daily samples 2026-07-29 to 2026-12-01 (archive metadata `as_of=2026-12-02`). No new source data downloaded. Script `benchmark_era5_baselines.py` uses Python standard library. It computes persistence and trailing 7-day-mean rolling-origin forecasts at 1/3/7-day leads for daily maximum 2m temperature, precipitation, ET0 and 0–100 cm soil moisture (24 rows). Split is first 70% training, next 15% validation, final 15% test; p90 thresholds are derived from training values.

## Results (MAE; pooled four sites)

| Variable | Lead | Persistence | Trailing 7d mean | Interpretation |
|---|---:|---:|---:|---|
| Tmax °C | 1d | 3.321 | 2.723 | Mean baseline lower MAE |
| Tmax °C | 3d | 4.213 | 2.773 | Mean baseline lower MAE |
| Tmax °C | 7d | 4.013 | 3.114 | Both have about −2.2°C bias |
| Precip mm/day | 1d | 6.460 | 5.351 | Both extreme-event MAE >11 mm/day |
| Precip mm/day | 3d | 7.727 | 5.103 | Tail threshold 5.8 mm/day; few tail samples |
| Precip mm/day | 7d | 6.343 | 6.446 | Persistence slightly lower |
| ET0 mm/day | 1d | 1.326 | 0.969 | Mean baseline lower MAE |
| ET0 mm/day | 3d | 1.487 | 0.914 | Mean baseline lower MAE |
| ET0 mm/day | 7d | 0.950 | 0.966 | Persistence slightly lower |
| Soil moisture m³/m³ | 1d | 0.00429 | 0.00759 | Persistence lower |
| Soil moisture m³/m³ | 3d | 0.00941 | 0.00998 | Persistence slightly lower |
| Soil moisture m³/m³ | 7d | 0.01139 | 0.01099 | Mean baseline slightly lower |

Exact MAE/RMSE/bias/tail counts are in `baseline_results.csv` and `.json`. Final corrected rerun measured 0.010209 s wall and 0.015625 s process CPU on this host. No GPU used. These timings describe only the small Python baseline.

## TSLib not run

The pinned TSLib repository HEAD inspected was `4e938a1767106324dd753b2a44832bf870a0252e` (2026-04-18). Its MIT license is permissive for the code; its README notes limited bandwidth/no active feature development and warns historical benchmarks can be stale. ClimateOS has no existing TSLib integration. Its broad dependency stack is not present. Project setup documentation recommends Python 3.11 and Torch 2.5.1/cu121; this host has Python 3.14.4 and RTX 5060/CC 12.0, a likely compatibility mismatch with that older stack. No package was installed, and no DLinear or AI model was executed.

## Meaning and next benchmark design

These are internally consistent ERA5 reanalysis forecast baselines, not independent-observation skill. Very short seasonal sample, common source-derived targets, pooled sites, few extreme rain samples, and no confidence intervals constrain interpretation. Next approved experiment should use a genuinely archived issue-time forecast and independent gauge/station validation, blocked by year and site, with seasonal naive/persistence baselines, preregistered metrics, and interval estimates. Only then compare a pinned TSLib model in a separately approved environment. Never treat future reanalysis values as known exogenous forecasts.
