# Milestone 11 • Cache admission

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../backend/store.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

Compute need from used payload, outstanding reservations and incremental bytes. Check enough removable bytes exist before eviction.

**Observed** — The cache test refused admission with a pin and a read lease.

## Independent work

Show a two-worker race if reservations are omitted.

1. Why can free disk exceed the configured cache?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Eviction trade-offs.
