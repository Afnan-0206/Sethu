# Milestone 18 • Capacity prediction

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../intelligence/models.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

Ridge regression fits one-step capacity from last value, moving average and EWMA. Minimize prediction errors in bytes per second.

**Observed** — EWMA had the lowest pooled mean absolute error in the initial table.

## Independent work

Compute signed errors separately for outage starts and recoveries.

1. Why can low MAE hide poor outage detection?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Adaptive rank.
