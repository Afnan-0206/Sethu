# Milestone 02 • HTTP lifetimes

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../engine/src/fetch.cpp) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

Use a libcurl easy handle per attempt. Its smart pointer releases the handle on ordinary scope exit. A callback translates failures to a short write.

**Observed** — The controlled origin supplied bytes through an actual loopback connection.

## Independent work

Make a test where a 404 returns a body. Prove it never becomes content.

1. What crosses the C callback boundary?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Metadata and integrity.
