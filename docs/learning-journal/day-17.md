# Milestone 17 • Demand learning

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../intelligence/models.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

Features use completed past blocks. Train on the earliest blocks and select the decision threshold on validation F1.

**Observed** — Recent mean outperformed logistic regression on mean test F1. A future-perturbation test passed.

## Independent work

Add a last-block classifier and compare top-three precision.

1. Why can a random split overstate future utility?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Capacity prediction.
