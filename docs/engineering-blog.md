# When the simpler download scheduler won

A teacher has a few minutes of internet access left. Five students need a worksheet and eight want a video. Which transfer should go first? The answer can change if the laptop already has two verified megabytes of that video. In SETHU the transfer engine and the scheduling experiment share that constraint.

## The awkward moment between a miss and a hit

When two students request a missing file a second apart, they can share one transfer. The second learner still waits. Reporting both events as successful hits would hide the cost of that wait. SETHU groups work by version while keeping each deadline in its own request record.

For a waiting job, a simple policy divides pending demand by remaining bytes. This favors files that unlock many requests cheaply. It can also postpone a very large job indefinitely. The experimental alternative combines estimated completion, slack, demand, age and importance. An oldest-first rule takes over when a job has waited too long.

## Resuming without trusting an offset

A local byte count alone cannot identify a remote representation. The C++ child saves a strong validator, sends an If-Range condition and checks both the returned identity and the exact range before appending. An ordinary complete response replaces the partial. After closure the child verifies the digest, and the coordinator independently verifies before renaming.

A separate database records whether that blob is ready. A crash after rename can leave the ledger behind the filesystem. On startup, the coordinator rehashes blobs and completes outstanding receipts when the bytes match. Tests also terminate the worker midstream and check that the next process requests the actual saved offset. A second test deliberately corrupts the prefix.

## A result that changed the product

The simulator replays identical arrivals and capacity across competing policies. Its 50 synthetic traces include short windows, bursts, cache pressure and shifting subjects. A held-out chronological interval drives each comparison. The [results](experiments/results.md) give benefit per byte 69.87% mean on-time availability and the adaptive candidate 57.36%. The former won 39 pairs, tied six and lost five.

Removing the hard oldest-first override raised the adaptive result to 68.69%. One plausible explanation is that overdue jobs keep a scarce link occupied after their original deadlines are already out of reach. This needs a held-out test with a bounded service share. The current default is benefit per byte.

Demand prediction also challenged the design. The logistic model's average F1 was 0.4007, below the recent-average baseline's 0.4258. In a separate small retrieval check, a local low-rank model missed an exact term when truncation removed a direction from a tiny corpus. Keeping a lexical score floor repaired the regression test. Full-text retrieval remains the default.

## Accounting has a cost

The coordinator originally committed usage statistics for every local read. A second mode coalesces access events on the event loop and flushes them before eviction, analytics reads, shutdown and regular dispatcher ticks. File readiness and job transitions keep their original transactions.

At 100 simulated clients on one laptop, the median aggregate rate across three bursts rose from 24.52 to 32.52 MiB/s. A sudden shutdown can lose recent usage counters. Client and server shared an event loop during this test, and the immediate mode ran first. It would be misleading to promise the same improvement over Wi-Fi.

## What would change the next design

A real trial must establish how often students need the same version, whether deadlines are meaningful, whether peers can reach the edge host, and who can authorize local copies. If duplicates are rare or the network blocks nearby clients, that changes the product priority more than another model would.

[Study method](experiments/method.md) · [Prior work and interview guide](research/prior-art.md) · [Reproduction procedure](../README.md)
