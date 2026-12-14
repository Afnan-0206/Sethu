# Architecture • first release design

This is the Day 1 design. See [implemented responsibilities](runtime.md) and [ADR 0002](../decisions/0002-runtime.md) for the current process pool, catalog, recovery and research boundaries. Live prediction remains disabled.

```mermaid
flowchart LR
    B[Phone or laptop browser] -->|LAN HTTP| A[Python API and coordinator]
    A --> D[(SQLite)]
    A --> P[Scheduler and cache policies]
    S[Seeded simulator] --> P
    A <-->|Commands and events over pipes| W[C++20 worker]
    W -->|HTTP GET| O[Approved origin]
    W --> T[Private partial files]
    T -->|Coordinator validates and publishes| F[Local library]
    F -->|Read leases| A
    A -->|Observed samples| M[Bandwidth estimates and optional forecasts]
    M --> P
```

## Walk one request through the system

1. A browser asks for an approved resource ID. The Python application resolves its current version and license. A ready file can be served immediately. A miss creates a request with its own deadline. In one transaction join or create the unique active job for that version.
2. Group pending requests by version. Preserve individual deadlines even when they share a job. Pass only information available at decision time to a shared policy function. Until measurements justify complexity, compare simple orderings. Explain the selected job and constraints in the decision log.
3. Reserve space for partial and completed data, considering existing reservations. Protect pinned files and active readers. Refuse or defer a job when no safe capacity exists. The [worker](../decisions/0001-worker.md) streams bytes into private staging with bounded buffers. Failed transfers must leave the ready library usable.
4. On resume, validate the representation and exact response range before writing. If the origin returns the entire object, restart separately. A digest of local bytes is a consistency record. Claim source integrity only after matching a trusted expected digest.
5. After the writer closes the file, validate it, rename on the same filesystem into an immutable version path, then commit ready metadata. A rename and a SQLite commit cannot form one atomic transaction. On restart reconcile unfinished jobs, orphaned managed files and missing ready files before serving. Never serve staging files.
6. Serve the ready version over the LAN, track bytes actually sent and release the read lease on completion or disconnect. A ready file is evidence of availability. A completed client transfer is a separate outcome.

## Responsibilities and sequencing

| Boundary | Owner and contract |
| --- | --- |
| Public library and admin | FastAPI under `/api/v1`, catalog IDs, separate admin authorization. Start with health, catalog, requests and content. Serve UI assets locally once APIs work. |
| Persistent state | One Python writer owns SQLite migrations, versioned records, requests, attempts, reservations and metrics. Keep transactions short and outside streamed I/O. Decide WAL after measuring contention. |
| Network and transfers | C++ owns sockets, file handles, retries and passive measurements during an attempt. Python controls dispatch and budgets. Unknown connectivity is a valid state. |
| Policies and evaluation | Python functions consume immutable snapshots. Simulator and coordinator share them. Forecasts must be optional, timestamped and replaceable with simple baselines. |
| Browser | React and TypeScript after real APIs. Separate loss of the edge host from loss of its upstream. Ordinary LAN browsing first. |

## Threat model and operating assumptions

Assume a trusted laptop operator, untrusted client input, fallible origins and a private LAN with possible curious peers. Only distribute content with permission and retain attribution. Default to loopback. LAN mode must be explicit. Restrict admin access to the host initially. Keep sensitive operations off plain LAN HTTP. No interception, public listeners or arbitrary URL proxying.

Validate catalog sources and redirects, enforce configured destinations and timeouts, and keep TLS checks enabled. Use opaque managed names, reject path escapes and symlink surprises, and never evict user files. Bound request sizes, concurrent streams, queues, retries, disk and bandwidth. Start prefetch disabled. Keep minimal local aggregates, redact diagnostics and define retention before any pilot. These are design requirements awaiting implementation and tests.
