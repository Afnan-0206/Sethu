# Milestone 20 • Document retrieval

Accelerated engineering record, 2026-12-14. This number follows the original plan. It does not record a day of learner attendance.

## Guided study

Read [the implementation or procedure](../../intelligence/retrieval.py) and the [evidence register](../../SESSION_HANDOFF.md). Allow 60–90 minutes for this review after the previous checkpoint. The goal is to explain the decision and reproduce the evidence or name the outstanding dependency.

FTS ranks indexed text. Optional low-rank TF-IDF matches related chunks without external models. Preserve a lexical floor.

**Observed** — The exact-match regression passed. The small relevance benchmark favored FTS.

## Independent work

Create five paraphrases before seeing results and score reciprocal rank.

1. Why can low-rank projection suppress a rare topic?
2. Which input or assumption changes the answer most?
3. How would you reproduce a failure safely?
4. Which resource or measurement limits the result?
5. How would you defend this design against a simpler alternative?

No student solution or assessment has been recorded. For measured costs and limitations see the [experiment report](../experiments/results.md). Next review — Comparative study.
