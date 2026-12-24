# Four-site retrospective · 2015–2024
Ten joint site-month flags fall in just five distinct months. December 2019 and September 2023 each involve three sites, with different membership. These are overlapping grid diagnostics, not ten independent disasters. No local forecast skill, site ranking or causal attribution follows.

## Predeclared analysis
[Methods §2.2](https://arxiv.org/html/2612.31133v1) and [AIMIP design](https://arxiv.org/html/2605.06944v4) inform a local historical adaptation. Follow the ten-year methods window despite the unresolved 2025 caption. No AIMIP model simulation, ensemble comparison or paper reproduction. Adapted [#251](https://github.com/simon947161/eco-agent-system/blob/38fbbe3a663771fa95ffd60d37c03ddff4a22043/docs/research/weekly-intake/2026-12-24/compound.py) own-source logic with exact rational arithmetic from reported decimals before CSV display. No change to registered outcomes.

Each of four 16,802-day series yields 552 complete months. Per site and calendar month use 36 paired 1979–2014 values. Type 7 P90 averages sorted values 32 and 33, P10 values 4 and 5 (one-based). Strict exceedance of temperature and strict shortfall of precipitation. 1,728 reference rows are diagnostics only, eligible=False by design. All 480 test rows eligible, common 120 months, none missing or structurally censored. Source-specific minimum P10 values ERA5 2.9 mm and SILO 0.9 mm. Neither product had zero monthly total in the test window. Zero P10 remains a structural failure elsewhere, not evidence of drought absence. Median departures are in monthly.csv. No SPI or SPEI fitting.

Site | Hot n (%) | Dry n (%) | Joint n (%) | Dry given hot % | Marginal product % | Year resample joint % | SILO dry n | Dry disagreements /120
---|---|---|---|---|---|---|---|---
Dinner Plain | 24 (20) | 8 (6.67) | 1 (0.83) | 4.17 | 1.33 | 0–2.50 | 13 | 9
Batlow | 14 (11.67) | 11 (9.17) | 3 (2.50) | 21.43 | 1.07 | 0–5.00 | 10 | 11
Tumut | 14 (11.67) | 10 (8.33) | 2 (1.67) | 14.29 | 0.97 | 0–4.17 | 8 | 8
Wagga Wagga | 18 (15) | 12 (10) | 4 (3.33) | 22.22 | 1.50 | 0–6.67 | 13 | 9

## Dates and persistence
Each season has 30 eligible months per site, each calendar month ten. DJF groups December, January and February by membership, no complete cross-year season required. See summary.json for all denominators and conditional rates (null for no hot months).

Site | DJF / MAM / JJA / SON counts | Months | T excess °C and P shortfall mm in date order
---|---|---|---
Dinner Plain | 1 / 0 / 0 / 0 | 2019-12 | (0.523,22.1)
Batlow | 1 / 0 / 0 / 2 | 2018-10, 2019-12, 2023-09 | (0.365,4.65), (1.103,9.85), (0.600,27.15)
Tumut | 0 / 0 / 0 / 2 | 2018-10, 2023-09 | (0.623,3.5), (0.175,19.2)
Wagga Wagga | 1 / 1 / 0 / 2 | 2018-04, 2019-10, 2019-12, 2023-09 | (1.730,8.0), (0.753,3.4), (1.640,0.8), (0.213,14.55)

Maximum observed joint run one month per site. Neither endpoint is flagged. No conclusion about daily duration or within-month coincidence. Extra decimals show arithmetic margins only, not measurement precision.

## Robustness and limits
Using each product's own P10, 37/480 dry flags differ. Exploratory drill-down: SILO does not flag low rain in either October 2018 joint cell or Batlow December 2019. This is a label comparison only. Never replace ERA5 rain in the paired detector. Snow, 09:00 versus UTC boundaries, terrain, interpolation and reanalysis biases could matter. Shared underlying observations cannot be excluded.

All descriptive intervals include zero. Seed 258, 2,000 whole-year draws of ten calendar years with replacement, fixed thresholds, central 95% Type 7 range. Few distinct event years, December–January boundaries, longer persistence and reference sampling uncertainty limit inference. Empirical products use held-out marginals. A theoretical 1% needs independent exact 10% tails. Seasonal mixtures, dependence and changing means complicate comparison. No significance tests or long-run trend claims.

HYPOTHESIS_ONLY: root-zone depletion may suppress actual ET and latent cooling and increase sensible heating. Test storage change against precipitation, inflow, actual ET, runoff, drainage, snow and human transfers. Test net radiation against latent, sensible, ground and storage fluxes in common units and intervals. ET0 is demand, Morton ET is modelled. Neither supplies independent flux measurements. Radiation, wind, vegetation, synoptic advection and snow confound inference. No intervention advice.
