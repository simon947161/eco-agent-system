# Numerical verification

**SYNTHETIC**. Scalar RHS per taskbook, both stable slopes −k and separator slope k/2. The open zero basin on uniform [-1,1] has length fraction (1+b)/2. At exactly b the trajectory stays there. The infimum shock leaving that open basin is b. For u=x/b in (0,1), integrate log[u(2−u)/(1−u)²] between target and start, divide by k. Independent first-entry check in test_models.py is within one RK4 step. Signed shocks use absolute distance to zero. Linear control dx/dt=−x.

| case | k | exact basin | returned /161 | conditional time | min censored | t from .2 at h=.001 |
|---|---:|---:|---:|---:|---:|---:|
| base |1|.75|120|3.314|.5|3.764|
| A |.65|.90|144|5.950|.8|5.260|
| B |1.3|.65|104|2.125|.3|3.644|
| linear |1|1|161|3.626|missing|2.996|

T=20, tolerance .01. At .4, A returns at 7.34 and B approaches .6. A k<.85 alert gives a false positive for A and false negative for B. Baseline at T=4 has first censored shock .225 despite true separator .5. See results/metrics.csv and sensitivity.csv.

**REFERENCE_MODEL_ONLY**. Independent Stommel 1961 symmetric two-reservoir equations, dimensionless thermal anomaly y, salinity x, signed exchange f=(2x−y)/.2. dx/dτ=(P−x)/6−|f|x, dy/dτ=1−y−|f|y. Equal volumes, equal opposing exchange, opposite imposed anomalies. P varies the salinity restoring contrast as an idealized freshwater proxy, no conversion to Sv, years or CO₂. Synthetic choices δ=1/6, λ=.2, R=2. Constant P starts from its own thermal equilibrium. Ramps start at P=1 and move linearly to .9 or 1.1 in 1 or 5 time units. Initial x shift z at fixed y. Ramps change the starting state relative to stationary runs. Compare ramp rates with each other. No causal attribution of rate tipping from this alone.

Solve f from x=P/(1+6|f|), y=1/(1+|f|) with 60 bisections per bracket. Negative leading real part reported with sign reversed at final thermal root. At P=1, thermal f=−1.06791 and haline +.21909 are stable, saddle −.30703 separates flows. Salt-advection feedback permits a shock-driven switch without a stability loss. No fold crossing assumed. Independent four-variable flux test checks paired salt and heat sums to 1e−12 and trajectories to 1e−10. The logged step residual measures arithmetic closure only. At z=.05 P=1, T=6, h=.02→.0005 yields t=3.72→3.7005. See equilibria.csv, sensitivity.csv and tests.txt.

Use final uninterrupted entry in Euclidean radius after forcing settles (clock starts at shock). No entry by T is right-censored, including trajectories near the alternate equilibrium. Final sign changes are diagnostics only. Grid 41/81/161 points along one salinity slice gives P=1 return fractions .854/.852/.857 at T=20 and .01. Minimum sampled nonreturn .15 in all three, spacing .05/.025/.0125. This brackets a sampled transition with the adjacent returning point, cannot exclude narrow islands. At P=1.1 return fraction falls to .540 while conditional time improves from 5.887 to 5.623. At T=4 only 5/161 return. No inference of a global 2-D basin, asymptotic fate or observational warning quality.
