# WorldMonitor architecture review

Review pinned to upstream main commit `0e38c9cb3ec2f474f8ee4c46b390b5c2f45b5ead` (2026-12-12 UTC); no code copied or API called.

## Reusable operating patterns

WorldMonitor uses a multi-surface TypeScript app, map/visualization stack, API/edge and seed/relay services, scheduled collection, normalization, cache tiers, freshness metadata, rate limiting, stale-on-error, and atomic publication. Its seed pattern records fetch time and record counts and uses locking to avoid concurrent publishers. These operational ideas are relevant to four-site continuity: one durable publisher, explicit freshness, atomic activation, bounded retries, health checks, and preserving last-known-good data while clearly marking it stale.

ClimateOS already has versioned research snapshots and integrity/restore efforts (#220–222). The lesson is to connect that existing path end to end, not establish a second publisher or substitute WorldMonitor’s hosted feeds.

## License, hosted services and security

The upstream app/server/dashboard are AGPL-3.0-only. ClimateOS should not copy or integrate their application code without a separate license review. Hosted data/API/MCP access has separate EULA and paid tiers (observed pricing in upstream documentation: API Starter US$99.99/month, Business US$299.99/month), outside this task’s A$0 budget. SDK licenses do not grant rights to returned datasets.

Security patterns include environment-held secrets, Windows Credential Manager, session-token protected IPC, CORS, RSS SSRF checks, rate limits, and a noted DNS rebinding window. Any future adapter should use allowlisted endpoints, strict response-size/time limits, safe redirects, secret redaction, signed/hashed snapshots, and no user-controlled fetch URL. Local Ollama catalogue discovery is not evidence that an AI climate model is scientifically validated.

## References

- Pinned architecture: https://github.com/koala73/worldmonitor/blob/0e38c9cb3ec2f474f8ee4c46b390b5c2f45b5ead/ARCHITECTURE.md
- Source/license: https://github.com/koala73/worldmonitor/blob/0e38c9cb3ec2f474f8ee4c46b390b5c2f45b5ead/LICENSE
- Security practices: https://github.com/koala73/worldmonitor/blob/0e38c9cb3ec2f474f8ee4c46b390b5c2f45b5ead/SECURITY.md
- Pricing and API access: https://worldmonitor.app/pricing
