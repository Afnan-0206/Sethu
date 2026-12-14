# ADR 0001 • Run the transfer engine as a child process

**Date** 2026-12-14 · **Status** Accepted for the first integration, pending validation

## Problem

The library should remain readable through transfer failures. C++ needs to handle byte streams while the application coordinates requests, policy decisions and persistent state. A second network service would add another interface to operate.

## Alternatives

| Option | Benefit | Cost |
| --- | --- | --- |
| Standalone C++ service with a local HTTP API | Independently restartable, familiar tooling | Listener, authentication, service discovery and lifecycle |
| In-process Python extension | Low call overhead, direct memory access | Extension packaging, interpreter and thread lifetimes, shared crash domain |
| Child executable with standard pipes | Independent failure boundary, no worker port, CLI testable in isolation | Serialization, pipe backpressure and explicit child recovery |

## Decision and reasoning

Use the third option. Keep one deployable application. The Python coordinator starts one worker. Send versioned, size-limited UTF-8 JSON lines to stdin and read events from stdout. Reserve stderr for redacted diagnostics. This is a proposed protocol for a future worker mode. The Day 1 CLI has no worker mode.

Only control messages cross the pipes. A future start command carries a job ID, attempt ID, resource version, approved source and limits. The worker streams into a managed partial file. It reports progress and one terminal outcome per attempt when possible. The coordinator drains both streams, coalesces progress and ignores stale attempt IDs. Treat EOF without a terminal event as an uncertain outcome requiring reconciliation.

## Consequences

Python owns the persistent job ledger and publication decisions. C++ owns the active file handle and transfer state until it closes the file and hands it back. Never dispatch two writers for one version. Do not put file bodies in JSON. This division keeps SQLite out of the C++ build. For the Week 1 restart test a small headless Python harness can own persistence before FastAPI exists.

A child process provides fault isolation, not a security sandbox. Both processes must enforce managed paths and bounded work. A coordinator crash requires reclaiming or stopping an existing child before replacing it. Test malformed messages, slow readers, lost acknowledgements and restart between file rename and database commit.

## Review conditions

Revisit if measured IPC cost matters at the target transfer rate, the worker must outlive the coordinator, Windows packaging proves impractical, or more than one coordinator becomes necessary. Specify framing limits, timeouts and handoff semantics in tests before integration.
