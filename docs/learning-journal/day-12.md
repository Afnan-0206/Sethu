# Milestone 12 • Eviction trade-offs

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../simulator/replay.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

Scan removable entries and sort using the chosen policy. Measure bytes as well as object hits.

**Observed** — Six policies ran with a fixed scheduler. Simulation and live admission granularity differ.

## Independent work

Build a trace where LFU retains obsolete content after a topic shift.

1. When does FIFO beat LRU?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Local API.
