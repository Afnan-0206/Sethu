# Milestone 05 • Concurrency

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../backend/worker.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

Bound independent processes and serialize state changes on one event loop. The digest lock protects file ownership across processes.

**Observed** — Pause, resume and cancellation passed. A C++ thread pool was replaced by process slots in ADR 2.

## Independent work

Draw the ordering when pause arrives during child startup.

1. What prevents two attempts writing to the same prefix?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Persistence.
