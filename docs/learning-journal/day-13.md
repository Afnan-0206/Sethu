# Milestone 13 • Local API

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../backend/api.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

An immutable ID selects a managed blob. The response holds a read lease to the end of transmission.

**Observed** — A byte subrange matched the original and an invalid range returned 416.

## Independent work

Test a suffix range and HEAD response against an approved file.

1. How does a range change transfer accounting?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Device validation.
