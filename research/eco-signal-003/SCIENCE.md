# Evaluation and failure analysis

## P1 · VERIFIED clip experiment, negative comparative result

[Freeze](https://github.com/simon947161/eco-agent-system/issues/267#issuecomment-8030880073). 47 five-second files, 235 s. Fold 1–3 train 7 positive + 17 negative, fold 4 calibration 4 + 6, fold 5 locked 3 + 10. Unique sources and credits, not proof of separate dogs, households or sessions. Dog category restricted to bark descriptions. Selection by metadata, small convenience sample. Original replay on prior 12 remains macro-F1 .91608. Different splits preclude a paired deterioration estimate.

100 ms peak versus global RMS, active fraction at quarter peak RMS, peak-frame sign-change fraction and normalized first difference. Standardize using training mean and population SD, subtract squared positive-centroid distance from squared negative-centroid distance. Calibration chose 0 on frozen integer grid. No test tuning. All scored, no abstention.

Held-out method | TP/FP/FN/TN | Precision | Recall | Macro F1
---|---|---:|---:|---:
Always negative | 0/0/3/10 | undefined | 0 | .43478
RMS ≥2.5 | 2/4/1/6 | .33333 | .66667 | .57516
Centroid | 2/5/1/5 | .28571 | .66667 | .51250

Both missed 208030 and flagged thunder 156999, horn 179860 and knocks 235644 and 250026. Centroid also flagged 256512. Both correctly rejected 2 rain, 2 rooster and 1 wind. Results do not support replacing the rule. No confidence or population inference.

## P1B · VERIFIED small annotated event smoke test

[Freeze](https://github.com/simon947161/eco-agent-system/issues/267#issuecomment-8030926545). Separate experiment, not a cascade with P1. All 10 files processed without abstention. Left channel, 20 ms frames, RMS ≥10% of file peak, bridge ≤80 ms gaps, require ≥80 ms and peak frame zero crossing fraction .01–.25. Noncausal, uses future file peak. Greedy per-file descending IoU ≥.5, one match per side, stable index tie-break. Knock files have zero dog references. See timing.json.

46 reference dog events / 51 proposals in 37.26147 s. TP 42 FP 9 FN 4. Precision .82353 recall .91304 positive event F1 .86598. No event TN universe, so no event macro-F1. Mean matched IoU .82592, onset and offset MAE 20.98 and 40.75 ms, excluding misses. Predicted total 15.360 s vs 14.30159 s reference, bias +1.05841 s. Eight unmatched proposals within dog files, one on knock. 9 × 3600 / 37.26147 = 869.53 per valid hour, an unstable normalization of dense examples, not a household rate. One source supplies 21 of 46 events. File order selection, isolated sounds, unknown individual groups and short durations limit inference. Proposals remain separate from confirmed reporting.
