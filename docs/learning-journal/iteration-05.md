# Follow-up workshop • Coordinator recovery under controlled faults

Objective — Verify coordinator restart without a physical pilot. Prerequisites:
Linux/WSL, built release engine, Python backend dependencies. Allow 45–60 minutes
to reproduce and explain the tests. This is a generated loopback fixture, not an
outage, power-cut, real-device or field-utility experiment.

## What changed

- Wait up to five seconds at startup for a previous worker's per-object lease.
  If it remains busy, fail startup safely and release the library lock rather
  than modifying a partial file under another writer.
- Validate size and the trusted SHA-256 at publication so no receipt is marked
  successful for a mismatched object. This adds a streaming hash pass at the
  central publication boundary; large-file publication latency is not measured.
- Add a bounded unresponsive-origin mode to the existing controlled fixture.

## Reproduce

Build the engine release binary with the documented release preset. Then run:

```sh
python -m pytest -q backend/tests/test_coordinator_recovery.py
python -m pytest -q backend/tests
ctest --test-dir engine/build/release --output-on-failure
```

The matrix starts a new temporary coordinator child and kills only that process
at deterministic markers. Each test uses generated content and a new temporary
library. It checks persisted receipt state, reservation counts, ready-file hash,
recoverable retry and an isolated restored backup with the origin down.

| Fault | What was checked |
|---|---|
| After reservation, before transfer | Active becomes queued, reservation returns to zero, retry succeeds |
| Partial transfer | Abrupt child death and corrupted checkpoint prefix; retry produces the expected complete digest |
| Verified rename, before SQLite receipt commit | Reopening rehashes the object before marking it ready and marking the receipt done |
| Damaged rename | Recovery rejects same-length blob with wrong digest; pending receipt remains pending, retry verifies expected body |
| Prior object lease | Startup waits for an explicitly held lease to release before reconciling the partial |
| Unresponsive loopback origin | A real request waits without headers; kill coordinator, reopen, restore origin, retry |
| Injected low free space and corrupt publication | Dispatcher reports failed reservation without a stuck reservation; unverified publication rejected; explicit resume works |

Existing backend checks also assert protected reader leases and pinned files
are not evicted, and cached content stays readable when a fixture is down.

## Evidence and limits

The seven focused recovery tests passed; before adding the two final regressions, all 41 backend, simulator and intelligence tests passed with Linux Python
3.12.16, using only generated loopback data. Release CTest passed both CLI
and transfer suites using GCC 14.2.0. No host disk was intentionally filled,
no network setting was changed, and no physical device was involved. The
current benefit-per-byte default remains unchanged.

Process termination is not loss of filesystem power: actual fsync durability,
unresponsive-origin 30-second engine timeout in production, real network
disconnection, and pilot usability remain separate tests. The next step is the
authorized physical-device preflight, not claiming a completed pilot.

Independent exercise — Explain what happens after a crash between the verified
rename and the database update. Add a controlled test for a stale or damaged
checkpoint when a resource is paused.

Interview questions:
1. Why is a full trusted digest still needed after block hashes?
2. How can a dead coordinator briefly leave a worker holding its object lease?
3. Why must an interrupted transfer not satisfy a receipt?
4. How does reservation differ from used space?
5. Why does SIGKILL not prove crash consistency on physical power loss?

Suggested commit: `test(recovery): exercise coordinator restart and storage faults`.
