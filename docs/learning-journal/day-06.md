# Milestone 06 • Persistence

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../backend/store.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

The database and the filesystem have separate commit points. Reconcile from trusted blob contents after a crash.

**Observed** — The interrupted-publication test reconstructed both an active partial and a renamed file.

## Independent work

Construct a table of crashes before and after each write boundary.

1. When can a ready row be untrustworthy?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Recovery review.
