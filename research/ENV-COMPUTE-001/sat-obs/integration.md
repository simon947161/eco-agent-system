# Integration into the unified Environmental Computing System

This package is product research and registry integrity checking, not a second climate platform. It depends on the shared contract/architecture proposed in ENV-COMPUTE-001 A/B Draft PR and existing Eco Engine/DESF data types. Integration path:

1. Product-specific isolated adapter reads only licensed source-native asset and records request/response identifiers, checksum, time, projection, scale, cadence, units, QC and licence.
2. Normalize names/units only through explicit conversion code; retain native fields. No cadence upsampling or fallback substitution.
3. Publish to Eco Engine as OBSERVED_STATE only if source is actual observation; model/reanalysis stays CONSTRAINED_ESTIMATE; test data stays SYNTHETIC_TEST.
4. A quality/uncertainty gate routes null/invalid/expired records to explicit OFFLINE/STALE and preserves gaps.
5. DESF consumes states only when required fields and support match the requested operation.
6. Relationship Explorer and four-site map show product-specific status and provenance in read-only projections.

No network/API query was run here. The JAXA status page records the service suspension and lists Earth API/G-Portal alternatives. Those are future candidates; their presence does not authorize access to a suspended EORC endpoint or prove a substitute asset is scientifically equivalent.

## Minimum future adapter contract

Input request: product identifier; site polygon/point; UTC interval; licence/access policy; maximum bytes/time; native cadence/CRS requirements.

Output field: source/product/version; acquisition UTC; valid-time; cell/footprint geometry; variable/unit; support/cadence; values or explicit no-data; quality flags; uncertainty; licence; response/checksum; evidence class; freshness status.

Failure result: typed error code, HTTP/DNS/auth status (redacted secrets), elapsed time, bytes, retry-after if supplied. No silent retry loops, credentials bypass or default fill.

## Relationship Explorer links

Create evidence links (not causal claims): GSMaP ↔ independent gauge/radar; P-Tree SWR ↔ radiometer/reanalysis; AMSR SMC ↔ soil probes; EarthCARE cloud/aerosol ↔ radiation context; satellite water vapour ↔ GNSS PWV; all to weather boundary and four-site map. Proposed process hypothesis: column moisture + circulation → precipitation → infiltration/storage → ET/LE. Each arrow needs independent observations and lag analysis; shared satellite/reanalysis upstream inputs can create pseudo-replication.
