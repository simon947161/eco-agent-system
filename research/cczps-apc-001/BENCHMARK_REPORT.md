# P2 | NEGATIVE_EVIDENCE

The preregistered candidate did not beat the strongest baseline. Across 6,144 paired stress cases, APC mean regret exceeded Single by 0.04616 (3.33% of Single regret). Paired seed-block bootstrap loss difference [0.02369, 0.06799]. Worst and tail loss also rose. No post-hoc baseline substitution. Single is the best of five prespecified competitors, not the best ablation.

| Method | Total loss | Mean regret | Worst | CVaR95 | Miss / false | Residual events | Mean info / delay | Reversible / permanent¹ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Single |16291.61|1.3874|15.877|13.638|57 / 1487|285|.00685 / .05433|2894 / 2120|
| Equal |17246.44|1.5428|18.152|14.791|76 / 1219|428|.01195 / .07714|2653 / 2074|
| Minimax regret |17415.05|1.5703|18.152|14.785|57 / 1522|363|.00422 / .07914|2918 / 2131|
| Adaptive robust |17159.33|1.5286|15.877|14.537|162 / 1554|376|0 / .07867|2984 / 1992|
| Information value |17638.50|1.6066|18.152|15.072|79 / 1132|463|.01557 / .08828|2583 / 2078|
| APC |16575.19|1.4336|18.152|14.528|59 / 1426|314|.01003 / .06202|2807 / 2144|

¹ Paths using each action at least once. An alert is any intervention against a no-action event (3584 positive, 2560 negative). Failed protection can leave an event despite an alert. Worst 308 losses form the tail. APC committed immediately 2120 times, switched from query to commitment 24 times, and stopped after one reversible intervention 998 times. No randomized causal effect of action type is inferred.

## Identification and ablations

Equal vs Minimax differed on 592 initial actions. APC vs Equal differed on 388 and APC vs Minimax on 632. All exceed 1%. Relative to APC, removing each component gives:

| Removed | Changed realized action pairs | Mean regret | CVaR95 | Implication on this grid |
|---|---:|---:|---:|---|
| Worst model term |797|1.5778|15.079|Retaining this term reduced regret but increased false alarms (1426 vs 1152).|
| Likelihood gate |0|1.4336|14.528|NON_IDENTIFIABLE. 2888 APC paths met the SD trigger, with no changed realized choices.|
| Paid acquisition |224|1.4078|14.097|Cheaper and fewer residual events without paid sensing.|
| Feedback |322|1.3628|13.066|Ignoring the bit did better on aggregate, at the cost of 1576 false alarms.|

APC ordered 84 samples and 140 simulated reviews. Total information charge 61.6, delay 381.037. Information may look valuable under the design distribution and still hurt out of model. The no-feedback ablation also stops buying information. These mechanisms interact. A zero action contrast does not prove identical internal scores.

## Stress strata and limits

| True mechanism | Single regret | APC regret |
|---|---:|---:|
| Bistable |1.0594|1.1376|
| Store |1.1491|1.1246|
| Lag |1.5395|1.5066|
| Unmodeled pulse |1.8017|1.9655|

The pulse stratum contributes 251.58 of the 283.58 excess cumulative loss. APC trails Single at both prices, both noise levels and each rate. APC beats the other four comparison methods on pooled mean regret. All strata, including the high-shock split, are in results/metrics.csv. See results/verdict.json for all paired intervals. No multiplicity or best-baseline selection correction. Repeated worlds and cost variants share draws. The 32 seed blocks measure noise sensitivity on a fixed synthetic grid, not population uncertainty.

This is a two-stage experiment with a single binary observation. Adaptive robust minimizes plausible worst loss; minimax regret replans against a stage-specific oracle. Neither is a complete DAPP implementation nor a proof of optimality over all history-dependent rules. Equal keeps equal family weights, VOI optimizes joint expected loss. The same noisily observed shock grid can miss the true state. The gate models precision alone. No evidence about actual human reviewers, real climate intervention efficacy, general CCZPS superiority or general impossibility.
