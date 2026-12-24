# Synthetic independent seven-day episodes
Use the locked PREREGISTRATION equations. All depths in mm over a fixed
unit area, one step per day, floating-point binary64. Positive rain part
defines forcing before the budget. Baseline x,z,w are observed signs for
storage, climate and soil. Latent u is persistent wetness, daily innovations
independent. Same weather path reused in both treatment worlds.
Irrigate once at start. Each day supply = S + P + I, Q = positive excess
over K, wet = supply − Q, ET = min(wet, demand × (wet/K)), D = fraction
of remaining excess over threshold, S_next = wet − ET − D.
No residual sink. Check all flux bounds and S_next − S − P − I + Q + ET + D
each step, then independent cumulative closure including starting stock.
Monotone non-expanding flux response under these settings implies
0 ≤ ΔS ≤ dose, stronger than absolute capacity. Overflow can erase memory.
saturated in JSON counts zero terminal contrast, including all sham episodes,
not measured soil saturation. Saturation unit test explicitly forces overflow.
Ignoring lateral exchange, rooting depth change, aquifers, snow, feedback
and plant adaptation precludes catchment or ecological valuation.

Reused #268 water.py and experiment.py equations and fold logic by adaptation.
First replay pooled raw arms, corrected to average two fold contrasts as
in parent. At saturation multiplication before division could round ET
above demand. Evaluating wet/K first kept the same equation and strict
bounds. No changes to preregistration, dose, tolerances or cohorts.
