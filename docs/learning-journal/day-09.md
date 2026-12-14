# Milestone 09 • Baseline orderings

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../backend/policies.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

Separate job snapshots from the source of time. Sort by policy score, arrival and stable key.

**Observed** — FCFS, shortest remaining bytes and static priority were exercised in replay and unit checks.

## Independent work

Write a three-job example in which all three choose different first jobs.

1. What does a stable tie break guarantee?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Community deadlines.
