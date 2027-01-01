# Session handoff • 2026-12-14

## 2027-01-01 controlled recovery update

Added a [coordinator fault matrix and review exercise](docs/learning-journal/iteration-05.md): synthetic loopback process termination, lease release, storage-reservation failure, unvalidated publication rejection, retry and backup restoration. Release CTest 2/2, all 41 Python tests before the two final regressions, and the expanded focused recovery matrix 7/7 passed. Do not interpret this as a physical power-cut or LAN pilot. The default scheduler and previous experiment artifacts are unchanged.

## 2026-12-15 update

The repository now tracks `origin/main` on GitHub. Added a read-only pilot preflight and physical-device guide in commit `91f7a4a`. Added an offline archive tool that refuses an active coordinator lock, records SHA-256 for each file, verifies the archive and restores only into a new path. Two targeted backup tests passed. The full Python suite passed with 36 tests and one dependency deprecation warning. Ruff checks passed. A real phone, authorized network and volunteers have not been tested. Review Git status before sharing.

**Status** — SETHU 0.3.0 local pilot candidate. The student requested accelerated implementation of the 30-day plan. [Review units](docs/learning-journal/README.md) record work and the remaining assessments. No 30-day attendance, real-user pilot or public release has been claimed.

## Resume

Read AGENTS.md, PROJECT_CONTEXT.md, ROADMAP.md, this file, the [workshop](docs/learning-journal/iteration-03.md), [runtime ADR](docs/decisions/0002-runtime.md) and [scheduler ADR](docs/decisions/0003-lab.md). Inspect current files and actual test results. All files were uncommitted in the local main branch at handoff. No remote was configured. Preserve existing changes. Do not publish personal material.

Use [the local URL](http://127.0.0.1:8787/) when active. Start with `./Start-Sethu.ps1` from Windows PowerShell or `bash scripts/demo.sh` in Ubuntu. Demo and normal state live in separate ignored directories. Admin credentials rotate and remain local. [Operating instructions](docs/deployment/run.md).

The [architecture](docs/architecture/runtime.md) uses a bounded pool of short-lived C++ children supervised by a single Python SQLite owner. The version identity is a trusted SHA-256. Content is exposed after validation, and read leases exclude eviction. Benefit per byte is the measured default for this pilot. Forecasters and prefetch experiments remain in the simulator.

## Verification

- New in 0.3.0, the [local lab](http://127.0.0.1:8787/#lab) replays a shared 600-second workload. V2 remains optional. [5,625 replays](docs/experiments/v2.md) rerun with matching CSV hashes. Mean on-time arrivals rose by 1.73 percentage points, with 5.37 more old waits per trace. Do not tune and claim a fresh evaluation on seeds 101–125.
- Release, Debug and ASan/UBSan CTest passed with five CLI cases and twelve transfer cases per configuration. The worker writes a local recovery digest per complete 128 KiB block. The final trusted SHA-256 remains mandatory. No power-loss guarantee. Ruff passed and 34 Python tests passed after adding a mismatched-pair regression test. One Starlette test client deprecation warning remains.
- Windows production build, Prettier and Chrome checks passed. Verified bookmarks, receipts, phone-width navigation, experiment controls, replay, CSV and JSON downloads and saved studies. Two isolated browser sessions requested the same generated HTTP & caching guide. They received separate receipts. The demo recorded one merged request and a 537,388-byte increase in upstream payload equal to the file length. The second browser context retrieved and verified the SHA-256. This used a local origin and one laptop. No physical phone was tested. Only two untouched demo guides remained after these checks.
- The queue API uses the dispatcher's current policy for rank. Active, delayed, paused and failed jobs have no eligible rank. Bookmarks persist in the browser. My requests uses temporary tab storage. Local operator credentials rotate at server restart.

## Previous verification • 0.2.0

- Ubuntu 26.04 WSL2, Python 3.14.4, GCC 15.2, CMake 4.2.3, Ninja 1.13.2 and Windows Node 24.14.1. Matched curl headers extracted in ignored storage. No global package changes. Use the locked Python and npm requirements.
- `bash scripts/check.sh` passed both suites in Release, Debug and ASan/UBSan. Five CLI and six transfer cases, repeated in three modes. Twelve Python tests passed in the full environment. Ruff lint and format checks passed. The test client warns that the installed httpx integration is deprecated. Review the replacement at the next dependency update.
- A separate clean source copy in var/clean passed minimal setup with a new venv, CTest and seven backend tests. A separate clean npm install and production build passed on Windows. The hosted GitHub workflow was authored but has not run remotely.
- Windows headless Chrome verified desktop and phone-width layouts, navigation, text and optional related search, wrong-token rejection, requesting content and opening a completed copy. No physical phone tested.
- 50 generated traces × 21 variants. Repeated runs yielded identical results.csv files. See [results](docs/experiments/results.md) and [method](docs/experiments/method.md). Access counters are coalesced and can lose the latest interval on an abrupt crash. Job state commits independently.

## Next decisions

Suggested local commits after review are `feat(engine): validate and resume immutable transfers`, `feat(library): coordinate the persistent cache and browser API`, `feat(research): replay workloads and report paired policy outcomes`, `feat(web): add the offline resource library and operator controls` and `docs: record pilot evidence and deployment limits`. Keep the original brief private until the owner has reviewed it.

Conduct a private physical-device trial with permission. Ask the student to explain the recovery invariant, simulator causality and negative ML result in their own words. Review independent exercises when supplied. Field conditions, release licensing, external CI execution and security review are pending. Keep LAN operation disabled unless authorized.
