# Data admission status (corrected)

|Source|State|Access/licence|Limitations|
|---|---|---|---|
|Archived four-site ERA5-derived input|VERIFIED, rerun|Existing public GitHub archive|Short date range; trailing nulls; reanalysis not issue-time forecast or station truth|
|NASA POWER PRECTOTCORR from MERRA-2|VERIFIED, downloaded and analyzed|Free, no use restrictions; cite POWER per project catalog|Reanalysis; area rectangles; no independent station data|
|NOAA PSL GPCP V2.3 monthly precipitation|VERIFIED, bounded 12-gridpoint subset|Free use; requested product copyright credit/acknowledgment and DOI citation; see GPCP_REPLICATION.md|Satellite-gauge merged; common period ends 2024-03; 2.5-degree grid|
|CMA CRA first-generation monthly `NAFP_CRA40_FTM_MON`|Metadata verified only|Registered users; exact reuse terms/API not confirmed|Not downloaded|
|CMA-RA V1.5 10km hourly `F.0049.0008.R001`|Metadata partial|Registered users; terms/API unclear|Product extent metadata says China; Australia coverage unverified|
|CMA SPA `id=21`|BLOCKED|Public SPA did not reveal product details|Needs Simon's account-side product identifier/terms|
|Other GPCP/GPCC/ERSST/ERA5-Land/JAXA/GNSS products|NOT EXECUTED|No new ingestion beyond bounded GPCP replication|Future separate scope|

NASA POWER registry: https://registry.opendata.aws/nasa-power/ . GPCP product license and NOAA PSL attribution links are in GPCP_REPLICATION.md.
