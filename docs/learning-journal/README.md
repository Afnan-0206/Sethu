# Apprenticeship review guide

[Follow-up workshop](iteration-03.md) covers the ninth scheduler, recovery checkpoints and paired replay design.

[Day 1](day-01.md) established the original foundation. The remaining implementation was accelerated in one session at the student's request. These are review units, not claims of 29 completed training days. Each includes an independent task and five prompts. Use the original 6–8 hour day plan for deeper work as needed.

| Unit | Topic | Evidence and gaps |
| --- | --- | --- |
| [02](day-02.md) | HTTP lifetimes | The controlled origin supplied bytes through an actual loopback connection. |
| [03](day-03.md) | Metadata and integrity | Corrupted prefix and inconsistent length cases were rejected. |
| [04](day-04.md) | HTTP recovery | The worker-kill test resumed at the actual persisted offset. Ignored and changed validators caused a restart. |
| [05](day-05.md) | Concurrency | Pause, resume and cancellation passed. A C++ thread pool was replaced by process slots in ADR 2. |
| [06](day-06.md) | Persistence | The interrupted-publication test reconstructed both an active partial and a renamed file. |
| [07](day-07.md) | Recovery review | The controlled transfer suite passed in three build modes. A wide-area throughput benchmark remains open. |
| [08](day-08.md) | Passive bandwidth | The test with 100 then 200 B/s produced 130 B/s. No samples yields unknown. |
| [09](day-09.md) | Baseline orderings | FCFS, shortest remaining bytes and static priority were exercised in replay and unit checks. |
| [10](day-10.md) | Community deadlines | The paired synthetic comparison selected benefit as the pilot default. |
| [11](day-11.md) | Cache admission | The cache test refused admission with a pin and a read lease. |
| [12](day-12.md) | Eviction trade-offs | Six policies ran with a fixed scheduler. Simulation and live admission granularity differ. |
| [13](day-13.md) | Local API | A byte subrange matched the original and an invalid range returned 416. |
| [14](day-14.md) | Device validation | Windows Chrome reached Ubuntu via loopback. No physical phone result exists. |
| [15](day-15.md) | Virtual time | Ten configurations and five seeds each were generated. |
| [16](day-16.md) | Metrics | A hand-calculated trace gave two deliveries, one timely request and zero immediate hits. |
| [17](day-17.md) | Demand learning | Recent mean outperformed logistic regression on mean test F1. A future-perturbation test passed. |
| [18](day-18.md) | Capacity prediction | EWMA had the lowest pooled mean absolute error in the initial table. |
| [19](day-19.md) | Adaptive rank | Adaptive scheduling underperformed benefit. Removing the hard age override helped. |
| [20](day-20.md) | Document retrieval | The exact-match regression passed. The small relevance benchmark favored FTS. |
| [21](day-21.md) | Comparative study | Two runs produced byte-identical results.csv. Timing measurements are separate. |
| [22](day-22.md) | API integration | Request receipts, protected settings and queue controls passed. WebSocket heartbeat is separate from UI polling. |
| [23](day-23.md) | Resource library | The production build and desktop library navigation passed in Chrome. |
| [24](day-24.md) | Mobile requests | At 390 CSS pixels the test requested a file and opened its local body. No physical device was used. |
| [25](day-25.md) | Observability | Analytics and experiment views rendered. Unknown values use a dash. |
| [26](day-26.md) | Failure rehearsal | A controlled 503 triggered retries and recovery. Pin and corruption tests passed. |
| [27](day-27.md) | Consent-based pilot | Pending permission and volunteers. No outreach, participant data or pilot results. |
| [28](day-28.md) | Performance | Batched counters improved the measured 100-client throughput. Order effects remain possible. |
| [29](day-29.md) | Technical reporting | The report generator wrote tables and a graph. External peer review is pending. |
| [30](day-30.md) | Release review | Local clean core and browser builds passed. Pilot, hosted CI execution, licensing and the learner defense are pending. |
