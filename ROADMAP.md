# Roadmap • accelerated local build

The [master plan](docs/initial-specification.md#17-thirty-day-development-roadmap) is preserved. The student requested implementation across the schedule in one session. This is a status record against milestones. No calendar-day progression or completed student training is implied.

| Original scope | Implemented or measured | Still open |
| --- | --- | --- |
| Days 1–7, P0 | Build, CLI, HTTP fixture, progress, digest, ranges, fallback, partial recovery, retries, cancellation and bounded worker processes | Broader origin compatibility, abrupt host power loss and adversarial storage conditions. Processes replace the planned thread pool. |
| Days 8–14, P0 | Passive transfer estimates, eight policies, cache reservations, six eviction choices, SQLite migrations, FastAPI, local serving and request merging | Authorized phone and multi-device Wi-Fi validation, real link interruption and a deployment-specific firewall plan |
| Days 15–21, P0/P1 | Seeded replay, 1,050 comparisons, feature removals, demand and bandwidth baselines, capped prefetch in simulation, offline full text and optional latent search | Calibration on permitted field data, validation of forecast quality after demand shifts and generalized search relevance. No live predictive prefetch |
| Days 22–26, P0 | React library, queue, community, analytics, experiments, settings, themes, Chrome checks and controlled failures | Broader accessibility and browser coverage, dedicated public deployment hardening and retention review |
| Day 27, P1 | [Interview plan](docs/research/prior-art.md) and [pilot procedure](docs/deployment/run.md) prepared | Actual volunteers, consent, physical devices, observations and follow-up changes |
| Days 28–30, P0/P1 | Repeated simulation, local concurrency comparison, optimized counters, clean core and browser builds, CI file, technical report, demonstration and interview material | Hosted CI run, independent student defense, naming review, licensing and release authorization |

## Follow-up implementation • 0.3.0

Added a ninth scheduler, paired validation on 625 shared inputs, a host-only replay UI, per-block recovery checks, request receipts and bookmarks. [Outcomes and limits](docs/experiments/v2.md) · [Review exercise](docs/learning-journal/iteration-03.md). The live default remains benefit per byte. The phone-width browser check leaves the physical LAN test open.

## Highest-value next changes

The [pilot preflight](scripts/pilot_preflight.py) and [physical-device procedure](docs/deployment/pilot.md) are available. Actual second-device access and volunteer feedback remain unverified.

Offline backup, archive verification and restore into a new directory are implemented in [scripts/backup.py](scripts/backup.py). A clean deployment and physical power-cut recovery remain to be tested. The [controlled coordinator restart matrix](docs/learning-journal/iteration-05.md) now verifies reservation, partial transfer, pre-receipt rename, stalled origin, injected storage scarcity and restored startup independently of a physical pilot.

1. Verify the physical LAN path on a permitted private network and record a fresh phone fetch with the fixture down. Preserve the distinction between origin loss and host loss.
2. Extend the wrong-validator and torn-checkpoint cases with unresponsive origins, filesystem exhaustion and power-cut durability. Measure true wire bytes outside regular operation only on controlled fixtures.
3. Freeze a revised fairness quota and test on unseen seeds across both low-duplication and bursty traces. Keep the simpler default until a consistent improvement is demonstrated.
4. Pilot relevance and demand estimates with permission. Monitor retrieval memory. Avoid extra live data use unless an explicit operator budget, aggregate accounting and user benefit have been validated.
5. Defer P2 multi-node synchronization, physical carriers, hardware ports, advanced optimization, federated learning and multilingual search until single-node deployment evidence exists.

[Day-by-day study and review](docs/learning-journal/README.md) · [Verification record](SESSION_HANDOFF.md)
