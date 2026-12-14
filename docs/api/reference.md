# HTTP API v1

Use the same origin as the application. The live [OpenAPI schema](http://127.0.0.1:8787/openapi.json) lists the request models. All routes below are relative to `/api/v1`. JSON requests are capped at 4096 bytes and 600 mutations per minute across this pilot host. Send Content-Length. Cross-origin writes are refused. Private library read access and resource requests are open to peers when LAN mode is explicitly enabled. Never put a token in a URL.

| Route | Contract |
| --- | --- |
| GET /health, /status | Process and database checks. Status adds configuration, cache, passive samples and aggregates. Server reachability cannot establish internet availability. |
| GET /resources | q, offset ≥0, limit 1–200, default 50. Returns items and total. Stable catalog insertion order. |
| GET /resources/{digest} | Descriptive fields, size and progress in bytes, attribution, status, deadline, demand and scheduling reason. Private source URLs are omitted. |
| GET or HEAD /resources/{digest}/content | Exact ready bytes, single range requests supported. Add download=true for attachment. 200 or 206. A missing or unready copy returns 409. |
| POST /requests | Returns 201 and a receipt. Body requires resource digest and opaque client string (12–100 chars), optionally minutes 1–43200 or null. The same browser and digest return the existing pending receipt, retaining its original deadline. A completed request permits a new receipt. |
| GET /requests/{receipt} | Random 128-bit capability. created, deadline, done and cancelled use Unix seconds or null. Status reports current resource state. Keep receipt private. |
| GET /downloads | Active first, then eligible resources in the current scheduler order, then blocked jobs. One-based rank is null outside the eligible backlog. This is a snapshot and can change before dispatch. |
| GET /cache/stats, /network/stats, /analytics | Payload occupancy and reservations, latest 60 attempt summaries and speed statistics, or aggregate application metrics. Rates in bytes/s. Null marks missing measurements. |
| GET /search?q=... | Up to 120 query characters. Ranked page excerpts. Add semantic=true for optional latent retrieval with FTS fallback. |
| GET /experiments | Synthetic aggregate JSON, null before a run. |
| GET /experiments/validation | Summary of the separate 625-pair synthetic validation or null before running it. |
| POST /experiments/compare | Loopback only. One comparison at a time. Returns the normalized configuration, trace hash, synthetic flag, capacity bins in B/s, per-policy measurements and 61 timeline samples. Invalid inputs return 422, LAN requests 403 and overlapping simulations 429. |
| GET /settings | Configuration plus supported policy names. |
| WS /events | JSON heartbeat every two seconds with active worker count and server time. Browser currently polls snapshots independently. |
| GET /operator | Verify a local bearer token. |
| PATCH /settings | Operator only. Supply changed fields. Workers 1–4, chunk 1024–524288 bytes, total rate in B/s (0 unlimited, else ≥4096), payload budget in bytes, retention 1–365 days, scheduler or eviction string. Pause jobs before changing workers, rate or buffer. |
| PATCH /resources/{digest} | Operator only. Set pinned boolean and priority 0–5. |
| POST /downloads/{digest}/{pause,resume,cancel} | Operator only. Changes the shared job for every requester. Invalid transitions return 409. Cancel releases managed partials. |
| POST /demo/{down,normal} | Local operator only, demo only. Refuse or restore subsequent fixture GETs. |

For a ten-minute synthetic comparison on the host, send the following JSON to `POST /api/v1/experiments/compare`. The [scenario schema](../../simulator/lab.py) specifies bounds and defaults. The request changes no live settings or resources. See [the study](../experiments/v2.md) for denominators.

```json
{"seed":42,"mbps":2,"availability":65,"pattern":"periodic","policies":["benefit","adaptive_v2"]}
```

The health field `local` identifies loopback configuration. The server independently enforces administrative and simulation permissions.

Example from an Ubuntu shell, with an uncached digest substituted for the placeholder

```bash
curl -fsS 'http://127.0.0.1:8787/api/v1/resources?limit=5'
curl -fsS 'http://127.0.0.1:8787/api/v1/requests' -H 'Content-Type: application/json' \
  -d '{"resource":"REPLACE_WITH_64_HEX_DIGEST","client":"opaque-example-browser","minutes":30}'
```

Response fields include id, resource, created, deadline, done, cancelled and status. A typical failed lookup returns HTTP 404 and `{"detail":"Unknown record"}`. Other responses include 403 for denied operator actions, 409 for state conflict, 413 for oversized or unbounded writes, 416 for an unsatisfiable range, 422 for invalid schema and 429 for exhausted mutation quota. Errors from the underlying file responder can be plain text. Admin authorization uses `Authorization: Bearer TOKEN` with loopback-only access. Never expose development credentials in logs.

The protocol is experimental. Receipt and job schemas can be extended within v1. A breaking change needs separate versioning and a migration plan.
