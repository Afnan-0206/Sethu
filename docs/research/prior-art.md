# Prior art and a testable question

Focused review, 2026-12-14. This is a starting bibliography, not a systematic review. The last column describes the boundary of the comparison based on the linked material. It does not establish the absence of features in a project.

| System | Documented capability shared with SETHU | What still needs testing here |
| --- | --- | --- |
| [Kolibri](https://kolibri.readthedocs.io/en/latest/manage/resources.html) | Offline education through curated channels imported online, from a peer or from removable storage | Can learner requests and deadlines tell an operator which approved items to fetch first? |
| [Kiwix Hotspot](https://get.kiwix.org/en/solutions/hotspots/) and [ZIM reader](https://get.kiwix.org/en/solutions/applications/kiwix-reader/) | Offline libraries and local distribution of packaged content | How often do requests concern smaller individual resources or updates outside a prepared collection? |
| [Internet-in-a-Box](https://internet-in-a-box.org/) | Community learning hotspot with selectable, downloadable collections | Would users benefit from changing the fetch order during a short connectivity window? |
| [Syncthing](https://docs.syncthing.net/users/syncing) | Block validation, temporary copies and replacement during peer synchronization | HTTP origins can ignore ranges or change representations. Browser requests have separate deadlines. |
| [Squid](https://www.squid-cache.org/Doc/config/cache_replacement_policy/) | Proxy cache replacement including LRU, GDSF and LFUDA in versions supporting that directive | Compare object hits with saved bytes and on-time availability in an explicit catalog. Do not intercept traffic. |

Offline access, shared downloads, prefetching and deadline scheduling all have precedent. A useful result could be a reproducible comparison that identifies when to keep a simple policy.

## Research connections

- [Design and implementation of the KioskNet system](https://svr-sk818-web.cl.cam.ac.uk/keshav/papers/10/kiosknet-journal.pdf) describes rural kiosks with vehicle-carried data. Delay-tolerant delivery motivates long gaps and durable queues. A single connected laptop has a different backhaul.
- [Scheduling broadcasts with deadlines](https://www.sciencedirect.com/science/article/pii/S0304397504004220) studies one transmission satisfying multiple requests with deadlines. That is close to our shared benefit objective. A fetched file also persists until eviction and still costs LAN transfer time.
- [On the Scale and Performance of Cooperative Web Proxy Caching](https://www.microsoft.com/en-us/research/publication/scale-performance-cooperative-web-proxy-caching/) uses traces and modeling to investigate cooperation. Measure locality on one node before adding peers.
- [BreadCrumbs: Forecasting Mobile Connectivity](https://research.google/pubs/breadcrumbs-forecasting-mobile-connectivity/) explores mobility-based connectivity forecasts. Start with passive transfer samples on a stationary server and avoid collecting movement histories.
- [Predictive edge caching through deep mining of sequential patterns in user content retrievals](https://www.sciencedirect.com/science/article/pii/S1389128623003110) links popularity prediction and prefetch. Test whether predictions justify their cost under hard byte budgets.
- [Cellular traffic offloading via Opportunistic Networking with Reinforcement Learning](https://arxiv.org/abs/2110.00397) considers deadline constraints with opportunistic delivery. Its mobile relays are outside the first release.
- [Latency Guarantees for Caching with Delayed Hits](https://arxiv.org/abs/2501.16535) and [Latency-Aware Caching with Delayed Hits](https://www.usenix.org/system/files/nsdi26-keren.pdf) highlight requests arriving during a fetch. Count them separately from immediately usable hits. Two policies can save the same upstream bytes yet expose learners to different waits.

## Proposed contribution

**Hypothesis.** Under bursty duplicate demand and intermittent service, ranking by the number of requests still likely to benefit per additional upstream byte, with an explicit fairness rule, improves on-time availability over straightforward orderings. It may fail at low duplication, under bad forecasts or when long transfers repeatedly restart.

For a ready-to-run job j, estimate the sum over its pending requests of the probability that each deadline will be met if j runs next. Divide by expected additional bytes including restart risk. A file with three requests due at 2, 8 and 9 minutes and an estimated completion in 5 minutes has two potentially timely beneficiaries under a deterministic estimate. Counting all three would overstate immediate benefit. This estimate is a design candidate. It needs calibration.

Handle zero-byte objects through validation. Treat unknown lengths and stale forecasts separately using conservative fallback and bounded exploration. Requests without deadlines still accrue waiting time. Reserve service for old jobs and report the effect of varying the reserve. Do not use future arrivals or actual future outage lengths when ranking.

1. Generate and save seeded arrival, size, deadline, source-version, range-support and connectivity traces. Include stable links, recurring windows, abrupt outages, no duplicates, bursts and tight storage. Start with a single transfer slot and fixed cache policy.
2. Replay identical traces for FCFS, shortest remaining bytes, EDF, static priority, highest distinct demand, benefit per byte, round robin and the candidate. Fix tie breaks and switching costs. Compare with a small offline optimum on tiny instances as an upper bound only.
3. Predefine a horizon H. Use accepted, deduplicated user–version requests with deadlines within H as the denominator. Include misses and unfinished requests. Count a success if a validated copy becomes available to that requester by the deadline, including immediate hits. Report zero denominators as undefined. Separately measure completed client delivery when instrumented. Count distinct users too.
4. Report median and p95 waits with the unfinished fraction, worst waits, per-user service, upstream payload bytes including failed attempts and prefetch, and decision cost. For savings, state the reference explicitly, e.g. one full successful transfer per identical fulfilled request and version. Also compare equal-workload runs so dropping work cannot masquerade as savings.
5. Vary cache policy separately, then test interaction. Compare FIFO, LRU, LFU, seeded random, size-aware and adaptive eviction. Disable prefetch initially. Ablate forecasts, aging and restart cost. For prediction, split chronologically. Record raw traces, configurations, seeds and paired differences across independent repetitions, including losses. Keep simulation, controlled transfers and volunteer observations separate.

## User discovery before optimization

Invite 3–5 willing classmates and one teacher or library operator for short conversations with consent. Do not ask for browsing history or personal files. Record anonymous counts or broad categories and discard individual notes after summarizing. No interviews have been conducted.

1. Think of the last resource you needed but could not access. When did you need it and what happened?
2. How many other people needed the same version? How did you share it, if at all?
3. When internet access failed, could nearby devices still communicate? Would a local Wi-Fi server be permitted?
4. Which formats, sizes and deadlines recur? Who could authorize a local copy and keep it updated?
5. If only one file could finish before class, how should a group choose? What would be an unacceptable wait?
6. What current workaround would be hard to replace? How would you tell that a new tool helped?

If deadlines are rare, test waiting time as a primary outcome in a separately documented study. If duplicates are rare, challenge the savings assumption. If the LAN blocks peers, validate an authorized alternative before the pilot. Continue controlled fixture and simulator work independently.
