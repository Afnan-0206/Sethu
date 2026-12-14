# Milestone 26 • Failure rehearsal

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../backend/tests/test_app.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

Isolate failures in temporary storage. Disable the fixture without disrupting unrelated connections.

**Observed** — A controlled 503 triggered retries and recovery. Pin and corruption tests passed.

## Independent work

Add a forced write-error fixture without filling a real drive.

1. What must the server be able to do when the origin is unavailable?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Consent-based pilot.
