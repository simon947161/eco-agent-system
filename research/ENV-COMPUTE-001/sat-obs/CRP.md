# CRP — SAT-OBS-001

Question: Which satellite resources can be responsibly connected to the shared ClimateOS Environmental Computing System and HEAT-001?

Result: no product sample was accessed. Official JAXA status states EORC endpoints for AMSR, EarthCARE, GSMaP, P-Tree and FTP are suspended after an unauthorized-access incident. JAXA Earth API and G-Portal are listed as alternatives, but each dataset's STAC metadata/licence and native cadence must be checked. Earth API lower-cadence aggregates are not equivalent to native high-cadence product streams.

Scientific limits: SWR is one surface energy term; TOA radiation is not surface flux; LST is not air temperature; column vapour is not precipitation/ET; microwave surface moisture is not root-zone storage. GEMS is outside four-site latitude; IMSR unresolved. Satellite regional products cannot infer plant heat duty.

Reproducibility: python -m unittest -v test_registry.py; offline JSON integrity checks only. No empirical statement about availability at a particular pixel/time is made.

Recommendation: keep all products NOT_RUN; blocked or research-only as the product registry says. Reassess official status, then obtain one licensed minimal asset through an authorized available endpoint and build a product-specific isolated adapter with QC/uncertainty and an independent ground comparison.
