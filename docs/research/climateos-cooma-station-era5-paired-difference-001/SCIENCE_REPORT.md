# Airport · historical station minus ERA5, 2015–2024

P1 COMPLETE for labelled calendar months with time-boundary limitations. No exact alignment or inference of forecast accuracy. Station and gridded products can share observations.

Variable | n/120 | Bias | MAE | RMSE | Median | Year-block 95% bias range
---|---:|---:|---:|---:|---:|---:
Extrema midpoint °C | 103 (85.83%) | −0.985 | 0.987 | 1.060 | −0.976 | −1.058 to −0.918
Monthly P mm | 95 (79.17%) | +0.846 | 13.960 | 19.252 | −2.600 | −2.012 to +4.477

Across 95 matched months only, station 4561.4 vs ERA5 4481.0 mm, +80.4 mm (+1.794% of grid sum). Opposite signs cancel. January 2022 had 59.0 versus 130.8 mm (−71.8); December 2023 had 136.0 versus 77.9 mm (+58.1). These observed extremes illustrate scale, not a recurrence estimate.

Label group | T n | Bias °C | P n | Bias mm
---|---:|---:|---:|---:
DJF | 26 | −0.778 | 24 | +4.267
MAM | 28 | −1.043 | 21 | +2.171
JJA | 25 | −1.250 | 25 | −2.624
SON | 24 | −0.865 | 25 | −0.080
2015 | 11 | −0.996 | 6 | +5.600
2016 | 10 | −0.967 | 8 | −5.9375
2017 | 10 | −0.957 | 7 | −0.257
2018 | 10 | −0.834 | 11 | +0.973
2019 | 11 | −0.807 | 12 | −0.125
2020 | 11 | −0.940 | 11 | −5.355
2021 | 11 | −1.026 | 12 | +1.942
2022 | 10 | −1.016 | 11 | −2.236
2023 | 9 | −1.126 | 10 | +12.850
2024 | 10 | −1.212 | 7 | +2.657

All seasonal and annual statistics are conditional monthly averages, not annual totals. Both variables pass ≥60 months, ≥5 years and each season ≥10 months across ≥5 years. Each of 10 years has ≥6 matched months for each variable. Resample calendar years with replacement 2,000 times (seed 263), pooling paired months within drawn blocks. Type 7 central 95% bias ranges describe resampling only. Ten years do not resolve representativeness, missingness, clock, model structure or instrument uncertainty.

## Missingness and sensitivity

Valid max/min/midpoint/P/joint days 3622/3630/3617/3606/3578 of 3653; complete months 107/111/103/95/90. All airport exclusions in the target variables were absent rows. March P has 6 of 10 months, August and September 10 each. June and November T have 7 each. ERA5 mean temperature on excluded months 11.597 vs 12.332 °C included. Excluded P months average 51.20 vs 47.17 mm included. This flags selection and seasonal composition, without identifying missing station values. Restricting to 90 jointly complete months gives −0.981 °C and +0.819 mm.

Fixed +10/+11 scenarios yield T bias −0.957/−0.894 °C and P +0.505/+0.459 mm. ERA5 hourly mean instead of extrema midpoint gives −0.407 °C. Temperature definition materially changes magnitude. Hourly sampling can miss true extremes. Snow water equivalence, wind, point vs cell terrain and elevation may matter; no source superiority or causal partition follows.

## Visitors · PARTIAL, separate support only

Valid max/min/midpoint/P/joint days 3118/3153/2920/3070/2657; full months 39/37/36/52/34. T n=36 (30%), bias −0.080 °C, MAE 0.331, RMSE 0.488, median −0.014. P n=52 (43.33%), bias −1.792 mm, MAE 15.519, RMSE 22.242, median −5.0. Matched sums 2459.9 vs 2553.1 mm (−93.2 mm, −3.650%). Only 2015–18 qualify as T blocks, no interval. P blocks 2015–18 and 2020 contain 49 months, bias −1.420 mm, interval −10.429 to +6.228; remaining years excluded. All 34 joint months are in 2015–18. No extrapolation, pooling or site comparison. See results JSON for every group, count and sensitivity.
