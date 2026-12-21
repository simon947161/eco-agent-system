# Data admission report

## Admission rule

An adapter may ingest a source only after its geographic coverage, variable definition and unit, temporal cadence, issue/valid time, revision history, licence, authentication, quality flags, and reproducible small sample are verified. Reanalysis must be labeled reanalysis; gridded/interpolated daily products must not be labeled station observations.

## Current disposition

- **ERA5 daily archive:** accepted solely for the bounded baseline reproduction. Existing four-site Open-Meteo payload identifies Copernicus ERA5 reanalysis, has 126 daily rows/site (2026-07-29 through 2026-12-02), archived retrieval time and matching SHA. This is not independent validation.
- **SILO:** suitable candidate for Australian daily climate context under CC BY 4.0, with product-specific caveat that gridded surfaces may be interpolated/infilled. The inspected four-site snapshot reports status `ok`, latest 2026-12-10 but common date 2026-12-05 and only two date keys (Dec 5 and Dec 10), each tagged `interpolated_grid`; it is not a training series.
- **ERA5-Land:** candidate global land reanalysis (hourly, approximately 9 km, 1950 onward per CDS). Check precise variable definitions and the CDS licence/terms at download time.
- **MERRA-2 and JRA-3Q:** comparison products, not admitted. Their coarser grids/cadence, authentication, processing differences and domain-specific bias require a harmonization study.
- **CMA-RA V1.5:** hold. The catalogue identifies 10 km/hourly fields and long historical coverage but its spatial extent metadata indicate China despite a global-sounding product title. Australia coverage, account access and license/sample were not confirmed.
- **JAXA P-Tree/GSMaP/JASMES/AMSR/EarthCARE:** refer to #229 for product inventory. Service availability is volatile; verify the exact product endpoint, release, latency, access and terms before any adapter or download. No new satellite data accessed here.
- **GNSS-MET / Ginan:** refer to #228. Station/network access, ZTD/PWV processing, antenna metadata, licensing and comparison with independent radiosonde/reanalysis require a separate admission record. No GNSS files processed here.

## Minimum adapter contract

`source_id`, `product/version`, `retrieved_at_utc`, `observed_or_valid_time`, `issued_at_utc` where applicable, `site/grid geometry`, variable+unit, QC/representation flag, licence/attribution, immutable input hash, expected cadence, coverage gaps, and a bounded freshness state (`FRESH`, `LAGGING`, `STALE`, `MISSING`, `INVALID`). Reject silent unit conversion, timestamp substitution, and stale data without a visible status.
