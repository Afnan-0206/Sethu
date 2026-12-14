# SETHU • demonstration and interview kit

Use these as drafts after reviewing the implementation. Keep a clear account of AI assistance, what you implemented or changed yourself, and the limits of the evidence. No claim of field deployment or external publication is supported.

## Two-minute live demonstration

**0:00–0:15.** Show the Demo mode label and library. “An unreliable uplink should not take the local library down. This laptop runs both the server and a controlled test origin. All material shown here was generated for the demo.”

**0:15–0:35.** Search for round robin. Open the local scheduling notes. “The browser reads an approved copy by its SHA-256 identity. We can search local pages while the upstream is unavailable.”

**0:35–0:55.** Request a larger uncached guide from two browser profiles. Open Community requests. “The two deadlines are independent. The pending job is shared.” Only claim two waiting requests if both arrived before publication. Prepare a low bandwidth cap before recording if necessary.

**0:55–1:20.** From a signed-in host page, pause the attempt and switch off new fixture requests. Reopen the first document. Resume, show the failed attempt and restore the origin. “The worker needs a matching validator and exact byte range. A complete replacement response starts over.” Avoid showing the token. Do not disable a real network.

**1:20–1:40.** Open the completed file and Network. “Reported payload includes retries when the worker reports them. These counters are estimates. Controlled tests compare the recovered bytes against a known original.”

**1:40–2:00.** Show Experiments. “On 50 synthetic traces, benefit per byte averaged 69.87% on-time availability. The adaptive experiment averaged 57.36%. That result changed our default. A physical field trial remains the next validation step.”

## Five-minute technical presentation

| Minute | Visual | Argument to defend |
| --- | --- | --- |
| 1 | [Two-resource example](tutorials/day-01.md) | Partial progress can change which jobs fit before an outage. |
| 2 | [Architecture and data model](architecture/runtime.md) | One mutation owner, many readers, bounded child processes and a private staging area. |
| 3 | [Worker code](../engine/src/fetch.cpp) | Trace 206 validation, fallback on 200, trusted digest and recovery after rename. |
| 4 | [Comparison chart](experiments/deadline.svg) | Same traces and seeds, chronological model evaluation, expiration and wait accounting. |
| 5 | [Measured table](experiments/results.md) | Explain counter batching, weaker ML outcomes, limitations and the proposed phone pilot. |

## Portfolio description

SETHU is a local edge library that merges resource requests, validates resumable transfers and serves approved learning materials through a browser. It pairs a C++20 worker with a FastAPI coordinator, SQLite and a React client. The accompanying simulator makes it possible to compare scheduling and cache strategies on identical demand and connectivity traces.

## Résumé drafts

- Developed and tested a local edge library with range-validated C++20 transfers, SHA-256 verification, persistent job recovery and browser-based distribution.
- Compared eight scheduling policies across 50 seeded synthetic workloads. Benefit per byte achieved 69.87% mean on-time availability versus 53.00% under FCFS.
- Evaluated batched SQLite access accounting with 100 simultaneous loopback clients, measuring 32.52 MiB/s versus 24.52 MiB/s with immediate counter commits under a controlled 1 MiB workload.

Keep only statements you can personally substantiate. Avoid claiming 100 users or measured internet savings.

## Technical defense

Try the first pass without notes. Score each answer 0 for missing, 1 for a correct definition or 2 for an explanation tied to code and a failure case. Repeat the weakest section after the related exercise.

1. Draw the two network paths. What fails independently?
2. Trace an ignored Range header from status line to disk. What invariant protects the partial?
3. Explain RAII, file locks and why crash recovery still needs separate logic.
4. Reconstruct a renamed file whose transaction never committed.
5. Which API operations can change every user's job? How are they authorized?
6. What does a read lease protect? How would a slow client affect eviction?
7. How would a maliciously large file be contained? Which storage bytes remain outside the configured budget?
8. Reproduce the synthetic example in which a hard aging override makes multiple requests late.
9. Why could a higher hit rate coexist with longer waiting times?
10. Which features would leak future request information? Explain the perturbation test.
11. What does a synthetic seed control? Why were the timing fields excluded from the byte comparison?
12. Why should we avoid generalizing the 100-client loopback measurement to a school?

The [review guide](learning-journal/README.md) supplies exercises and deeper questions. Student answers and live interview evaluation are still pending.
