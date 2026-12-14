# Milestone 03 • Metadata and integrity

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../engine/src/fetch.cpp) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

A SHA-256 digest uses constant-size working memory over a stream. A trusted expected digest and length form the identity contract.

**Observed** — Corrupted prefix and inconsistent length cases were rejected.

## Independent work

Stream a 1 MiB fixture into EVP using 8 KiB buffers and count reads.

1. Who supplies the expected hash?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — HTTP recovery.
