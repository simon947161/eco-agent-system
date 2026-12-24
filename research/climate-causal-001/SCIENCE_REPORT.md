# PARTIAL · pretrained gate BLOCKED
Synthetic only. Three-seed means. Each estimate cell gives ATE / signed
bias / mean absolute error / PEHE (last column instead uses width).
Exact seed-level values, counts and wall seconds in P1.json and P2.json.

|case|paired truth|raw|saturated OLS|cross-fit AIPW, width|
|---|---:|---|---|---|
|random|2|1.995/−.005/.210/.284|2.009/.009/.048/.164|2.009/.009/.053/.201|
|null|0|3.329/3.329/3.329/3.332|.019/.019/.065/.224|.026/.026/.062/.265|
|heterogeneous|2.002|5.817/3.815/3.815/3.948|2.021/.019/.065/.224|2.027/.026/.062/.282|
|hidden|0|4.636/4.636/4.636/4.651|4.787/4.787/4.787/4.850|4.802/4.802/4.802/.678|
|water mm|8.193|24.193/16/16/16.510|8.193/0/0/0|8.193/0/0/.398|

Treatment predicts outcomes under the null because assignment selects high
baseline responses. Identification requires consistency of the specified dose,
no interference or multiple versions (SUTVA), and strong ignorability
(conditional exchangeability and positivity). The generator ensures these
for observed controls. Hidden u breaks exchangeability even with marginal
propensity .5. Narrow intervals cannot fix omitted causes.
Training cell propensities span .10–.90, minimum arm 9 across folds.
Saturated regression averages within each of eight pretreatment cells.
AIPW adds held-out inverse-propensity weighted residuals to the plug-in
contrast, guarding against one nuisance misspecification under identification.
Its rough 95% width uses 3.92 times score SD divided by √n, a population
approximation including variation in X, not conditional finite-cohort
coverage. Seeds reused across designs. No coverage claim.

One independent day per episode, all depths mm. Weather regime set before
assignment, not future observed weather. S_next = S_prev + P + I − ET − Q − D.
Overflow Q removes excess above capacity, ET uses wet fraction × demand,
D releases half remaining excess over 75% capacity. No final clamp.
Maximum absolute residual 1.11e−14 mm. Shared forcing in paired worlds
makes CATE exact per cell. At high initial storage, high rain and low
capacity both arms saturate. Deterministic cells explain near-perfect OLS,
not landscape validity. ET, overflow and drainage mediate treatment and
would leak post-treatment information. Real carryover, lateral flows,
nonstationarity and atmospheric feedback invalidate simple episode transfer.
All supported OLS controls meet descriptive gates. No model comparison,
real attribution, field advice or production decision follows.
