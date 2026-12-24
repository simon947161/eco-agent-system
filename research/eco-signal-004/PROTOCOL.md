# Paired benchmark protocol

[Freeze before acquisition](https://github.com/simon947161/eco-agent-system/issues/274#issuecomment-8031680405) and Git selection 442dbcd06d3439e1d33577decc099250cbd66ffa. Purpose: does adding a recording-level gate to the same pulse localizer reduce false proposals without losing dog events? Neither the gate nor a predicted interval grants a reviewed duration.

## Cohort

Use fixed, isolated NIGENS recordings as supplied. Recording-level class from dog versus knock or engine directories. Reference intervals from independent dog annotations, zero dog targets on the two non-dog classes. Every file stays whole, never split adjacent frames across folds. Group by the source-series token after + or the code after underscore before hyphen. No old P1B file or duplicated digest allowed among new audio files. Split by metadata before reading the new audio and labels. Proxy groups cannot guarantee dog, household or session independence. Calendar timestamps, effort in field, distance, weather, measured noise and mixed continuous household recordings unavailable. No future forecast, aging or time-generalization claim.

## Locked comparisons

1. Pass all through previous offline detector. First channel, nonoverlapping 20 ms frames including final partial frame. Active at ≥10% of file peak RMS. Merge gaps ≤80 ms. Keep spans ≥80 ms whose peak frame has sign change fraction in [0.01,0.25]. Uses future file context.
2. Gate by max frame RMS / root mean frame energy ≥2.5 over 100 ms frames. For variable lengths the final partial frame gets equal weight.
3. Apply the frozen ESC centroid from ../eco-signal-003/results.json to those same variable files. Adapted features: ratio, fraction ≥25% peak RMS, peak-frame sign change fraction and normalized first-difference RMS. Prior z-score and threshold 0 retained. This is a transfer check across corpora.
4. New gate using 20 ms log ratio, active fraction, peak sign changes and four log ratios of lag-difference energy to peak energy. Lags 1/4/16/64 samples describe coarse frequency content. No FFT, speech recognition or semantic inference. Fit population z-scores and class means on training recordings only. Squared distance to negative center minus squared distance to positive. Choose integer threshold −6 through 6 on calibration event F1, tie-break by gate macro-F1, then closest zero then larger. Compare on untouched test without tuning.
5. Same gate abstains within ±0.5 inclusive. Primary conservative scoring counts abstentions as no output including all missed references. Negative abstentions thus count as correct negatives for binary metrics. Do not infer accuracy among answered files from this convention. File and exposure coverage reported separately.

## Scoring

Recording gate decisions and recording with ≥1 emitted event are scored separately. Gate macro-F1 averages positive and negative class F1, null for absent reference class. Events use prior greedy descending IoU ≥0.5, no cross-file or double match. F1 = 2TP/(2TP+FP+FN), no event true-negative universe. Onset/offset MAE and IoU conditional on matches. Duration bias is summed proposal minus summed reference seconds. Per-file aggregate contributions retained in paired-results.json without redistributing annotation times.

FP/h = 3600 × unmatched emissions / all valid recording seconds. Report full and negative-only exposure. Exploratory percentile intervals resample source groups with replacement, equal number of groups per draw, 2000 replicates seed 274, sorted ranks 50 and 1950. Few heterogeneous clusters, intervals conditional on these examples, a zero interval may reflect no observed errors. No field inference or significance test.
