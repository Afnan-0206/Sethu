# Follow-up workshop • Scheduling under uncertain connectivity

**Objective** — Explain when a deadline boost helps, what it costs and how to preserve a good download prefix after damage. This is an accelerated review unit. Leave the student assessment open.

Plan 60–90 minutes. Use a working demo, Python virtual environment and the C++ build from [setup](../deployment/run.md). Read [the policy](../../backend/policies.py), [the replay loop](../../simulator/replay.py), [the worker](../../engine/src/fetch.cpp) and [the comparison UI](../../frontend/src/Lab.tsx). Finish when you can reproduce a ranking, explain a failure and check a paired trace.

## Walk through the decision

One slot is free. File A has 2 MiB left with two students due in 2 seconds. B has 1 MiB left with one student due in 20 seconds. Ignore aging. Benefit per byte ties at 1 student per MiB. With 1 MiB/s estimated throughput, A earns 1.5 credits per MiB and B earns 1.025. At 0.25 MiB/s, A falls to 0.4375 and B rises to 1.10. A real measurement can become stale. This is why the heuristic is tested under interruptions.

```text
for each eligible file
    estimate time from remaining cost and observed speed
    sum bounded credits for distinct waiting receipts
    multiply by the age factor and divide by cost
sort highest score first and break ties by arrival order
```

For R receipts and J jobs, scoring is O(R) and sorting is O(J log J). Inspect [the weight equations](../decisions/0003-lab.md). Explain why the 35% cap alone cannot guarantee service. Change one input at a time in the [lab](http://127.0.0.1:8787/#lab). Check that zero availability produces zero transferred bytes. After changing the seed, compare the trace IDs.

## Work completed and tested

- Added V2, a queue preview, local bookmarks, per-tab request receipts, a host-only comparison lab and downloadable results. [Paired results](../experiments/v2.md) record the average gain, long waits and limitations. Keep the simpler default.
- Added fixed-size recovery checks. Corrupting the second full block in a fixture preserves 131,072 bytes. The trusted final digest is indispensable because the local log and sub-block tail may be damaged.
- Ran `bash scripts/check.sh` and reran Python checks after adding the pairing test. Both CTest suites passed across all three modes and 34 Python tests passed. TypeScript production build and Chrome checks passed. The test client emits a dependency deprecation warning.
- Remaining work includes physical LAN and power-loss behavior, model evaluation on permitted field data and overhead measurements for checkpoints. A phone-width viewport is a layout test.

## Independent exercise

Implement a C++20 function that returns the length of the longest matching prefix of two sequences of 32-byte block hashes. Accept two read-only spans and a payload length. Return only complete checkpointed bytes and cap by the shorter sequence and the payload. Stop at the first mismatch. Write cases for empty logs, a short tail, a missing second record and a third match after a second mismatch. Explain how you avoided arithmetic overflow.

## Five questions

1. When can rerunning the same request change the comparison denominator?
2. Why does a 206 response still require range and validator checks?
3. What happens when the log is flushed but the underlying drive loses power?
4. Why resample 25 seed columns instead of 625 independent rows?
5. How could V2 improve on-time arrivals while reducing fairness?

Suggested commit after review — `feat(research): compare deadline policies on paired intermittent workloads`. Next, test a fixed service quota on fresh seeds and conduct an authorized second-device trial. Keep these as separate experiments.
