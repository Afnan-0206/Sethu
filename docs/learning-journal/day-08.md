# Milestone 08 • Passive bandwidth

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../backend/policies.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

Estimate throughput with reported body bytes divided by monotonic attempt time. EWMA gives 30% weight to the new sample.

**Observed** — The test with 100 then 200 B/s produced 130 B/s. No samples yields unknown.

## Independent work

Compare a step drop under EWMA and a five-sample mean.

1. Why exclude idle time from active throughput?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Baseline orderings.
