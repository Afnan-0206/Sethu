# Milestone 28 • Performance

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../scripts/benchmark.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

Hash every response. Compare the same loads before and after coalescing access events.

**Observed** — Batched counters improved the measured 100-client throughput. Order effects remain possible.

## Independent work

Reverse the order of the two variants on a quiet machine.

1. Which data can be lost if the host stops before a flush?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Technical reporting.
