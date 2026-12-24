# #271 locked after P0 smoke, before P1 evaluation
Parent one-day sanity replay seeds 11,29,47 ×1600, mean paired 8.192675
and raw 24.19310258 mm (1e-7 tolerance). Extend to H=7, 960 independent
episodes per seed (same three), even/odd held-out folds. No exclusions.
Three independent fair signs x,z,w denote S0=50+20x mm, known baseline
weather regime and K=90+10w mm. Independent hidden fair u and seven
independent fair shocks e. Regime persists via r0=z, r'=0.6r+0.4e.
Daily P=max(0,5+3z+4r'+3u), demand=4-r'. T assigned before weather,
12 mm once at day 1 vs zero. Parent overflow → fractional ET → half
excess drainage above .75K. Shift drains .85 above .60K. Paired worlds
share u and shocks. X → T, X,u,e → weather/storage → terminal Y,
T → water → Y, u → T only hidden. Null and hidden are sham (zero dose).
Cases observed p=.5+.25x+.1z, randomized .5, null observed p, hidden
.5+.35u, poor .5+.49x, shift observed p. Expect positive storage response
attenuated by saturation, hidden spurious gain and unstable poor estimates.

Empirical paired terminal storage ATE, secondary cumulative Q,ET,D
differences. Exact conditional CATE by enumerating u and all shocks given X.
Only X,T,Y observed in training. Only X queried. No hidden variables,
future weather, fluxes, propensities or counterfactuals in inputs.
Same splits for raw constant contrast, saturated cell regression, AIPW
with training cell frequencies and regression, and genuine pinned CATEEstimator
(P0 passed, default stratifier, calibration off). Average held-out predictions.
Empty arm blocks cell methods, retain failure. Report per-seed signed and
absolute error, PEHE against conditional truth, support, runtime, nominal
95% AIPW score width and mean CATE sample interval width (512 draws).
No coverage inference. Same seeds across designs. No tuning.

Daily and cumulative closure ≤1e-10 mm, feasible fluxes, identity, saturation,
pairing and split tests mandatory. Estimates outside [0,dose] beyond 1e-10
fail physical check, never clip (also check absolute capacity). For model
support require verified real execution, physics pass, each observed,
randomized and null scenario mean absolute ATE error ≤1 mm and mean PEHE
≤2 mm, and no ATE or CATE physical failures there. Strict null bound tests
exact compliance separately from statistical tolerances. Hidden, poor and
shift diagnostic only. Same descriptive flags for baselines. Tested miss
means NOT_SUPPORTED, missing required run BLOCKED/PARTIAL.
