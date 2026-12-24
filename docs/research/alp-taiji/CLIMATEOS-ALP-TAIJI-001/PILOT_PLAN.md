# Australian Alps / Monaro gates
[NSW domain](https://www.climatechange.environment.nsw.gov.au/narclim/about-narclim/narclim-downscaling-process) and [parameters](https://www.climatechange.environment.nsw.gov.au/narclim/using-narclim-data/narclim-generations-and-parameters) support NARCliM2.0 4 km SE Australia 1951–2100 SSP1-2.6/2-4.5/3-7.0. Distinguish already corrected daily Tmin/Tmax and precipitation from raw before fitting. [BoM maps](https://www.bom.gov.au/climate/maps/index.shtml) rain since 1900, temperature since 1910 at product level. Individual coverage, station participation, redistribution terms, DEM datum/land mask, grid support and header units unverified. Require daily °C and mm/day after verified conversion. Independent 1 km truth BLOCKED.

    Station QC + terrain + catchment boundaries
            ↓                            ↓
    Climate historical overlap      Archived weather starts
    4 km → BC → candidate 1 km      Equal weights → residual ranks
    Area closure + tails            Lead-wise reliability + coherence
            ↓                            ↓
          Separate evidence records → human gate → Monitor

Proposed gates require fresh approval, A$0 CPU caps per step, stop on cap or failure.
1. 30 min metadata. Dinner Plain, Batlow, Tumut, Wagga Wagga and proposed Cooma. Hold out a whole elevation region and later years, rotate stations excluded from interpolation. Stop on shared reference leakage or missing rights.
2. 30 min fixtures. Equal-area subdivision rain 8 mm → four 8 mm cells → 8 mm. Unequal overlaps use area weights. No new spatial information.
3. 60 min small authorized sample. Paired coarsened reference versus bilinear/bicubic, then asynchronous historical distributions versus fine EQM and coarse EQM/CDF-t + interpolation. Compare catchment closure, wet runs, bias, P95/P99, spatial spectra, T–rain dependence and trend sensitivity. Stop on conservation failure or tail degradation. No training.
4. 60 min matched weather archive. Compare equal weights and past-only empirical residual quantiles with candidate using fair CRPS (pairwise dispersion excludes self-pairs), reliability bins, coverage, rank histograms and trajectory/variogram scores. Block-bootstrap initialization weeks. Stop if gains disappear out of year or coherence fails.
5. 15 min review only. Require independent sign-off and separate integration budget.
