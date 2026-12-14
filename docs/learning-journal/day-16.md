# Milestone 16 • Metrics

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../simulator/tests/test_replay.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

Define eligibility before ranking. A shared in-flight request is a miss at arrival even if its transfer is already underway.

**Observed** — A hand-calculated trace gave two deliveries, one timely request and zero immediate hits.

## Independent work

Compute the same trace after dropping the partial on interruption.

1. How should an empty denominator appear?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Demand learning.
