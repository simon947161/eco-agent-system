# P1 • NOT_SUPPORTED

See locked plan commit 80616c1950b14eaa6e3d46825a9d090c263c65cf. Each possibilities.csv data row (1-based case in design.csv) has hidden k,b, realized shock z, seed, observation window, shared signals, cost scale, three actual losses and seven action IDs (0 wait, 1 prevent, 2 conditional, blank refusal). Design rows preserve separate model losses, disagreement and validity. Synthetic scalar basin truth is analytic, horizon asymptotic. Conditional action pays even when dormant. The validity check is a configured range test, not external validation. No action applied to the ocean. 1,280 paired observations re-used at three prices. Window controls noise of an idealized estimator, no fitted observational series.

| unit price | worst | median | mean regret | missed / false | refused |
|---|---:|---:|---:|---:|---:|
| single |11.5|1.5|1.502|71 / 102|0|
| indicator |10|3|2.743|312 / 240|0|
| equal |11.5|3|1.013|9 / 305|0|
| minimax regret |11.5|3|1.013|9 / 305|0|
| candidate |11.5|3|1.243|51 / 305|62|
| no gate |11.5|3|1.013|9 / 305|0|
| no split |11.5|3|1.243|51 / 305|62|

All actions feasible. Decisions covered 95.15625% for gated methods and 100% otherwise. Refusals unresolved and charged wait. At price .5 and 2 candidate regret .825 and 1.609 vs robust .546 and 1.484. Pooled remaining events 172 vs 48. Missed alerts compare to untreated truth, so they need not equal remaining events. See results/policies.csv and audit.txt.

Disagreement in 1956/3840 price cases never separated equal and robust choices. Removing disagreement retention therefore changed zero candidate actions. Removing the gate restored robust performance. This design cannot identify a separate benefit from retaining disagreement. The indicator wins on unit-price worst loss but has the most misses. No threshold retuning. These are correlated stress cases within one synthetic family. No model weights as probabilities, general superiority, formal novelty or policy efficacy.
