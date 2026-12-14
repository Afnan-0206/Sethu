# ADR 0002 • Bounded process pool and immutable catalog

2026-12-14 · Accepted for the local pilot

The original single long-lived worker needs its own protocol parser and thread coordination. An in-process extension would share failures with the API. Use one short-lived Linux child per active transfer instead. A bounded asyncio dispatcher owns scheduling, retries, pause and cancellation. This trades process startup for isolation and a natural per-attempt event boundary. Review if process cost dominates small transfers.

The coordinator passes a size, SHA-256, buffer and rate as arguments to worker mode and writes a single approved URL to stdin. The working directory is private managed storage. Only the digest determines filenames. stdout carries bounded numeric progress events and terminal states. Single resource writers are serialized. A partial needs a matching strong validator and exact range, or the child restarts. The coordinator rechecks the trusted digest before publication and reconciles disk on restart. Treat a killed process as interrupted, never as success.

The first catalog requires trusted size and SHA-256 before acquisition. This bounds reservations and prevents ambiguous publication. Approve immutable sources through the local operator CLI. A new version is a new digest. Review unknown-length support only after implementing bounded reservations. A child is not a sandbox.

Keep the SQLite ledger on one event loop. Use short transactions, separate reader leases, and no shared database access from the worker. Run one ASGI process. Use a local development fixture for reproducible demos. Never depend on an external host for the demo.
