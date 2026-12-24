# FEASIBILITY_NOT_SUPPORTED under #271 preregistration
Security verified within scope. Physics passed. Official pretrained model
ran, failed scientific gate. Negative research result submitted for review.

## Seven-day storage effects in synthetic mm
Three-seed means, 960 episodes per seed per design. OLS uses saturated
treatment × sign cells. PFN is the mean of held-out official CATEEstimator
contrasts. Oracle is the paired empirical ATE. Last four columns apply to PFN.

|design|oracle|raw|OLS|AIPW|PFN|bias|MAE|PEHE|outside dose /2880|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|observed|3.851|13.560|3.787|3.660|3.611|−0.240|0.595|1.829|517|
|randomized|3.851|3.744|4.108|4.129|3.851|≈0|0.415|1.989|764|
|sham|0|11.170|−0.049|−0.164|−0.309|−0.309|0.751|2.026|2880|
|hidden sham|0|10.256|10.959|11.150|10.352|10.352|10.352|11.534|2880|
|poor overlap|3.851|16.292|unavailable|unavailable|10.132|6.281|6.281|11.021|1360|
|drainage shift|2.156|6.809|2.005|1.886|2.162|0.006|0.278|1.228|365|

The first three designs meet PFN mean absolute ATE tolerance (1 mm).
Null PEHE exceeds 2 mm. All three fail strict conditional dose bounds.
No estimated point CATE exceeded absolute bucket capacity. Sham contrasts
must equal zero for exact physical compliance. This severe criterion flags
ordinary sampling error too. Even ignoring sham, observed and randomized
CATE violations independently fail the locked gate. No clipping or retuning.
A randomized mean near truth masks seed estimates 3.766, 3.198, 4.588.
Conventional OLS meets ATE tolerance on supported designs but fails PEHE
and bounds. AIPW also meets supported ATE tolerance but fails sham bounds.
No superiority or broad impossibility inference.

## What the experiment identifies
Only X signs, assignment and observed day-7 storage enter context.
Held-out query contains X alone. No adaptive scheduling. Entire episodes
are split. AIPW additionally uses the held-out factual residual in its score,
never in nuisance fitting. For each row add T(Y−m1)/p − (1−T)(Y−m0)/(1−p)
to fitted m1−m0, training-cell p. With overlap and exchangeability this
corrects first-order nuisance error. If any held-out cell lacks training
support, discard the entire cell-method estimate, not selected episodes.
True assignment ranges .15–.85 observed, .5 random, .15–.85 given hidden u,
.01–.99 poor. Training minima 6,18,15,0 respectively. Poor empirical
frequencies reach 0 and 1 in all-seed aggregate. Predictions there extrapolate.
CATE target integrates all 256 equally likely latent/shock paths given X,
not the realized individual contrast. PEHE is RMS against that function.
Signed errors use estimated minus paired empirical ATE.

Well-defined timing and dose, consistency, no interference and positive
assignment with conditional exchangeability support adjustment. Hidden u
drives both allocation and rainfall and violates exchangeability despite
apparent observed overlap. Prediction and water accounting cannot identify
that effect. ET and runoff are mediators. Future rainfall is unavailable at
decision. Both potential trajectories share forcing, never estimator inputs.
The drainage stress changes the whole mechanism in both folds. This tests
sensitivity, not train-on-one/test-on-another domain transfer. Prior mismatch,
serial carryover within plots and distribution shift constrain generalization.

## Uncertainty and conservation
Mean nominal 95% CATE widths from 512 official sampled outcome differences
per query are 64.76 mm observed and 62.48 hidden. Wide intervals are not
calibrated physical bounds. AIPW rough population ATE widths (3.92 score
SD/√n) are 3.11 and 2.07 mm respectively. Different estimands, no direct
width ranking. Hidden bias persists. Three reused seeds cannot assess coverage.
See summary.log for all metrics and results.jsonl for all seeds.

Single-day frozen sanity reproduced. Mean irrigation partition over seven
days is 3.851 storage, 1.785 runoff, 2.064 ET and 4.300 drainage, total 12.
Shift increases drainage to 6.620. Max daily residual 2.043e−14 and cumulative
7.816e−14 mm across sampled worlds. These are process checks, distinct
from estimator errors. Physical trajectories are oracle scenarios, not a
fitted comparator. No physics constraint inside CausalPFN. An explicitly
constrained estimator remains an untested idea requiring separate approval.
No ecological benefit inferred from storage alone.
