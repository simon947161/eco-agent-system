# Locked before evaluation | #266
P0 official model NOT_RUN (mandatory auxiliary training). No surrogate model.
P1 in order random, null, heterogeneous, hidden. P2 water only after P1.
Each scenario uses seeds 11,29,47 independently restarted, 1600 iid episodes each,
three independent fair signs x,z,w and independent hidden fair sign u.
X → T,Y and T → Y (except null and hidden), u → T,Y only in hidden.
Binary T drawn at .5 random, .5+.3u hidden, .5+.25x+.1z otherwise.
Y0=3x+z+w+N(0,1) plus 4u only in hidden. Y1-Y0 in response units
respectively 2,0,2+x,0. Expect large naive null association, adjusted recovery
except hidden (nonidentified even with apparent balance).
Water signs map to initial storage 50±20, weather rain 8±6 and demand 4∓1,
capacity 90±10 mm. Same observed assignment. Apply 0/12 mm at start,
rain, overflow then moisture-limited ET then drainage above 75% capacity
(half excess), measure day-end storage. Expect positive mean, saturation attenuation.
No exclusions. No flux, u, propensity or potential outcome inputs.
Even/odd two-fold held-out predictions on identical rows. Difference of means
as constant CATE, saturated T×X-cell OLS (cell means), cross-fit AIPW
with empirical training cell propensities and same outcome regression for
double robustness under overlap. AIPW targets ATE only. Empty arms fail.
Target empirical mean paired effect and conditional contrast by X.
Report signed and absolute mean error, root mean squared CATE error,
propensity range, arm support, runtime and approximate 95% AIPW width
(3 seeds insufficient for coverage). Per supported scenario require mean
absolute ATE error ≤0.5 and mean PEHE ≤0.8 across seeds in native units
for pretrained feasibility, plus max mass residual ≤1e-10 mm and feasible fluxes.
Same thresholds descriptive for OLS. Hidden excluded from pass by design.
Missing model blocks verdict, tested miss rejects. No post-hoc tuning.
