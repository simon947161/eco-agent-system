# Locked evaluation · VERIFIED locally, independent review pending

[Protocol](PROTOCOL.md) · [raw numeric aggregates](paired-results.json) · [reconciliation](audit.txt). 55 new files, 17/14/24 fit/calibration/test, 6/4/10 proxy groups, 160.21/119.11/485.16 s. Calibration selected −1. Test comprises 15 dog files, six knock and three engine. 254 reference events, 85.691617 s reference duration. No tuning on new or previous holdouts.

Method | gate TP/FP/FN/TN | gate macro-F1 | event TP/FP/FN | P / R / F1 | duration bias s
---|---|---:|---|---|---:
Pass all | 15/9/0/0 | .3846 | 177/145/77 | .550/.697/.615 | +104.77
RMS | 13/1/2/8 | .8693 | 163/124/91 | .568/.642/.603 | −14.27
Prior centroid | 14/0/1/9 | .9564 | 174/112/80 | .608/.685/.644 | −16.05
New centroid | 14/0/1/9 | .9564 | 174/112/80 | .608/.685/.644 | −16.05
New with abstention | 13/0/2/9 | .9143 | 163/112/91 | .593/.642/.616 | −18.69

Method | mean matched IoU | onset / offset MAE ms | FP/h all [95% resampling interval] | FP/h negative only
---|---:|---|---|---
Pass all | .702 | 28.9 / 67.9 | 1075.9 [361.4,1656.1] | 552.5 [83.8,2698.1]
RMS | .690 | 30.3 / 71.1 | 920.1 [113.6,1426.5] | 221.0 [0,1285.5]
Prior and new | .699 | 29.0 / 68.9 | 831.1 [0,1325.1] | 0 [0,0]
Selective | .690 | 30.3 / 71.1 | 831.1 [0,1325.1] | 0 [0,0]

Both centroid gates made exactly the same decisions. The new features show no incremental benefit here. With a gate, observed false proposals fell by 33 versus pass-all at the cost of three matches. Thirty avoided proposals came from negative files, three from a rejected dog file. Both gates missed Dog+HB02_80_2.wav. All remaining 112 unmatched predictions occur inside dog recordings. These may include fragmented calls and timing disagreement. A class gate cannot distinguish them once a file passes. Selective mode abstained on two files (91.67% file and 98.31% time coverage), lost eleven matches and avoided no additional false proposals. Other modes cover all files.

The 195.477 seconds of pure negatives include isolated motors and knocks, not occupied homes. Zero resampled false events in this subset cannot bound future risk. WWA09 alone contributes 129 of 254 reference events. Whole-file peaks use future samples, so results have no live detection interpretation. The recording gate and event locator operate on the same files but do not classify individual pulses in a mixed scene. Long representative household exposure, authenticated real reports and individual/household/time generalization remain BLOCKED.
