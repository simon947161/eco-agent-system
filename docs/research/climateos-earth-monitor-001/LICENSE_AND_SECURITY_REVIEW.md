# License and security review

## Data/code separation

- SILO service states CC BY 4.0 attribution. Its daily grids can contain interpolation/in-fill and should carry that representation tag.
- Existing ERA5-derived Open-Meteo archive may be used for this bounded reproducible benchmark with source attribution; the archive hash and retrieval timestamp are recorded. Recheck Copernicus and intermediary conditions for any new bulk access or redistribution.
- TSLib source is MIT; that does not license training/evaluation datasets or model weights.
- WorldMonitor application/server/dashboard are AGPL-3.0-only. Do not copy code without compliance review. Its hosted API/MCP/data have distinct terms and paid access; no data API was used.
- Satellite products and CMA-RA/GNSS sources require product-specific terms and distribution checks; no new data were accessed.

## Adapter safeguards

Use allowlisted hosts, TLS, bounded response size and timeout, redirect validation, safe decompression, schema/type/range checks, immutable input hashes, secret redaction, no credentials in logs, least-privilege tokens, and visible stale/error status. Avoid user-supplied URLs to prevent SSRF. Publish through atomic versioned manifests and preserve last-known-good snapshot. Do not ingest Council data without a separate explicit data/access authorization.

## Scope

This is a static source/license review. It is not a penetration test, legal opinion, API acceptance test, or production security audit.
