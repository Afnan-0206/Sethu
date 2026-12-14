# Milestone 15 • Virtual time

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../simulator/traces.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

A one-second tick decouples experiment duration from the clock. Draw exogenous traces before policy execution.

**Observed** — Ten configurations and five seeds each were generated.

## Independent work

Add a trace containing one very short window and one large pending job.

1. Why separate arrival and eviction random draws?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Metrics.
