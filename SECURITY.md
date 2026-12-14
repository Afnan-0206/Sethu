# Security and privacy

Use only operator-approved, authorized resources and a private, trusted host. The application is a local research pilot. It has no public deployment configuration, TLS termination or multi-tenant user security. LAN peers can read content and submit requests. Browser identifiers are pseudonymous and easy to replace. No claim of unique physical people is implied.

## Boundaries

- Keep catalog approval on the host. Vet URL destination, DNS ownership, content rights, type, size and digest. An operator can approve internal HTTP services. There is no sandbox around origin access. No arbitrary client URLs, proxying, redirects or private traffic inspection.
- Assume exclusive trusted ownership of the data directory, local account and content publishers. Digest names, leases and path checks reduce accidents. Concurrent malicious filesystem mutation, a compromised operator and hostile document parsing require stronger isolation. Index only trusted documents. The PDF reader has page and input limits but no hard parser memory sandbox.
- A private loopback token rotates on start. Keep it out of source control and screen recordings. LAN mode disables admin HTTP. Use explicit disk and network budgets. Cache size covers payloads, not SQLite, temporary operating-system storage or indexes. Leave free space.
- Never commit personal notes, deployment data, token files, private URLs or model artifacts. Minimize logs. Default closed receipt and sample retention is 30 days. Active records and aggregate counters persist. Backups have separate retention.
- Verify a suspected issue with a controlled local fixture only. Report privately to the repository owner with a minimal redacted reproduction, version and impact. No public reporting channel has been designated.
