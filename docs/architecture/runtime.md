# Runtime and database reference

The reference implementation is a modular FastAPI coordinator and a bounded Linux process pool. Read [ADR 2](../decisions/0002-runtime.md) for the change from a long-lived child. The library uses immutable content IDs. A request never provides an upstream URL or an arbitrary path. Every file has a trusted expected size and SHA-256. The operator owns the allowlist and rights decision.

## Storage contract

[Migration 001](../../backend/migrations/001.sql) runs in a transaction when SQLite user_version is zero. Refuse later unknown versions. Hold an exclusive coordinator lock. One event loop performs all SQL. Disk hashing and document extraction run outside that loop. Keep SQLite's default rollback journal, one writer and short commits. Back up a stopped library as a complete directory. Never run multiple ASGI workers against it.

```mermaid
erDiagram
    RESOURCES ||--o{ REQUESTS : serves
    RESOURCES ||--o{ SAMPLES : attempts
    RESOURCES ||--o{ PAGES : indexes
    RESOURCES {
        text id PK
        text source
        text status
        int size
        int progress
    }
    REQUESTS {
        text id PK
        text resource FK
        text client
        real deadline
        real done
    }
    SAMPLES {
        int id PK
        text resource FK
        int bytes
        real seconds
    }
    PAGES {
        text resource
        int page
        text body
    }
    METRICS {
        text key PK
        int value
    }
    SETTINGS {
        int id PK
        text config
    }
```

| Table | Fields, invariants and query | Retention |
| --- | --- | --- |
| resources | 64-character digest PK, title/category/MIME/attribution and private source, nonnegative size, priority and pin, constrained status, progress, error, attempts, retry timestamp, last turn, stored/used timestamps, hits and decision reason. One row per immutable version also serves as its job. Lookup by digest and scan small catalog for policy decisions. | Until operator retires the library |
| requests | Random receipt PK, resource FK, hashed browser ID, created and optional deadline/done/cancelled timestamps. Partial unique index on pending resource and browser, time index for history. | Pending until served or cancelled. Completed and cancelled rows expire after configured days. |
| samples | Integer PK, resource FK, wall timestamp, reported body bytes, elapsed monotonic seconds, first response event latency and terminal result. Read latest IDs. | Configured days |
| settings | PK constrained to 1, JSON configuration validated by API, upsert on change | Until replaced |
| metrics | Text key PK and integer counter. Aggregate increments for merged demand, retries, evictions, bytes and lookups. | Lifetime of library |
| pages | SQLite FTS5 internal rowid, unindexed resource and page, indexed body. Logical relationship to resources maintained by application. | Delete on eviction or invalidation and rebuild from valid local files |

Timestamps use Unix seconds. Queued requests share a single digest. An active attempt owns a digest-specific file lock. Retries are capped at four attempts with exponential delays and jitter. Explicit resume resets the attempt counter. Administrator pause terminates the child and keeps the prefix. Cancel closes the pending receipts and drops managed staging. Round robin yields only with a saved validator. A process crash can leave a shorter prefix than the latest event. Recovery uses actual size. Strong ETags allow ranged retry. An origin without one restarts from zero. HTTPS uses libcurl verification, proxies and redirects are disabled. The application never appends an unexpected 200.

```text
accept approved digest → merge pending demand in a transaction
rank ready-to-run jobs → reserve bytes → mark active → spawn worker
stream to digest.part → verify size and hash → close → recheck digest
replace digest.blob on the same filesystem → mark ready and close receipts
on restart verify blobs, reconcile actual partial lengths, requeue interrupted jobs
```

Rename and SQLite commit do not form an atomic unit together. Startup handles a crash between them. Successful job transitions commit separately from batched read counters. A process crash can lose approximately one dispatcher interval of telemetry. Recovery after power loss is a separate question. No full filesystem fsync guarantee, orphan directory sweep or online background corruption scan is claimed.

## Recovery checkpoints

A partial file may have an adjacent binary `.chunks` log. Each full 128 KiB block adds one 32-byte SHA-256 record after the payload stream flush. This adds 256 bytes per MiB of checkpointed payload plus filesystem overhead. The configured cache budget covers payload. Metadata needs separate disk headroom.

When a strong validator permits a ranged retry, read and rehash full blocks sequentially. Stop at the first missing, torn or mismatched record and truncate the payload to the last matching boundary. The next accepted response trims stale log records. A matching prefix can include a short uncheckpointed tail. Corruption there is caught by the trusted final digest and may force a full restart. Recovery takes linear time in prefix length with a fixed block buffer. A checkpoint establishes local consistency only. It cannot authenticate a source or prove durability across a power cut.

## Operator and API

The queue exposes the current ordering from the same backlog function the dispatcher uses. Active transfers keep their slots. Retries in backoff, paused and failed work have no queue rank. The [lab](../decisions/0003-lab.md) uses shared policy functions and generated inputs in a background thread. The host accepts one comparison at a time.

[API usage](../api/reference.md) · [Deployment](../deployment/run.md). The UI polls snapshots. The optional WebSocket supplies a heartbeat. Theme and random browser token stay in local storage. The operator credential stays in memory for the current page. No analytics leave this machine. Local search indexes up to 200,000 text bytes, or the first 50 pages of PDFs up to 16 MB with 8,000 characters per page. Related search uses TF-IDF and truncated SVD on bounded overlapping chunks, with a lexical floor. It runs on demand with research dependencies. Missing models, empty terms and tiny corpora fall back to SQLite FTS. This approach cannot infer a meaning absent from the corpus. It returns excerpts only.
