"""Discrete seconds. Decisions see arrivals and past observations only."""

from collections import Counter, defaultdict
from math import ceil
from random import Random
from statistics import fmean, median

from backend.policies import Entry, Job, order, victims

from .traces import BLOCK, COUNT, START


def replay(
    trace,
    forecasts,
    scheduler="adaptive",
    cache="lru",
    prefetch="off",
    resume=True,
    omit="",
    *,
    merge_pending=False,
    timeline=None,
):
    rng = Random(trace["seed"])
    config = trace["config"]
    budget = config["budget"]
    sizes = trace["sizes"]
    stop = len(trace["rates"])
    pending = defaultdict(list)
    completed = Counter()
    arrivals = Counter()
    saved = {}
    partial = Counter()
    turns = {}
    waits = []
    upstream = lost = timely = hits = eligible = evicted = baseline = offered = (
        hit_bytes
    ) = 0
    forecast_bytes = useful_prefetch = 0
    speculative = Counter()
    last = None
    speed = None
    last_time = 0
    repeated = 0
    outstanding = set()
    all_timely = all_eligible = 0
    repeats = defaultdict(list)

    def finish(user, release, due, at):
        nonlocal timely, all_timely
        completed[user] += 1
        waits.append(at - release)
        timely += int(at <= due <= stop)
        all_timely += int(at <= due <= stop)

    for t in range(START, stop):
        if timeline is not None and (t - START) % 10 == 0:
            timeline.append(
                {
                    "second": t - START,
                    "served": len(waits),
                    "timely": all_timely,
                    "queued": len(pending),
                    "bytes": upstream,
                }
            )
        if t % BLOCK == 0:
            probs = forecasts[(t - START) // BLOCK]
            recent = [
                sum(b[i] for b in trace["blocks"][t // BLOCK - 4 : t // BLOCK])
                for i in range(COUNT)
            ]
        for i, user, due in trace["arrivals"][t]:
            all_eligible += int(due <= stop)
            if merge_pending and (i, user) in outstanding:
                repeated += 1
                repeats[i].append(due)
                continue
            arrivals[user] += 1
            offered += sizes[i]
            eligible += int(due <= stop)
            useful_prefetch += speculative.pop(i, 0)
            if i in saved:
                e = saved[i]
                hits += 1
                hit_bytes += sizes[i]
                saved[i] = Entry(
                    i, e.size, e.stored, t, e.hits + 1, e.priority, probs[i]
                )
                finish(user, t, due, t)
                baseline += sizes[i]
            else:
                pending[i].append((user, t, due))
                if merge_pending:
                    outstanding.add((i, user))
        if last not in pending or (scheduler == "round_robin" and t - last_time >= 5):
            jobs = [
                Job(
                    i,
                    q[0][1],
                    sizes[i] - partial[i],
                    tuple(x[2] for x in q),
                    1 + i % 3,
                    turns.get(i, -1),
                    probs[i],
                    0 if resume else partial[i],
                )
                for i, q in pending.items()
                if sizes[i] <= budget
            ]
            ordered = order(
                jobs, scheduler, t, speed, 300 if merge_pending else 120, omit
            )
            last = ordered[0].key if ordered else None
            if last is not None:
                turns[last] = last_time = t
        i = last
        if i is None and prefetch != "off" and forecast_bytes < 2000000:
            predictions = probs if prefetch == "ml" else recent
            options = [
                j
                for j in range(COUNT)
                if j not in saved
                and sizes[j] <= budget
                and j not in pending
                and predictions[j] > 0.5
                and sizes[j] - partial[j] <= 2000000 - forecast_bytes
            ]
            if options:
                i = max(options, key=lambda j: (partial[j] > 0, predictions[j]))
        capacity = trace["rates"][t]
        if i is None:
            continue
        if not capacity:
            if not resume:
                lost += partial[i]
                partial[i] = 0
                last = None
            continue
        speed = capacity if speed is None else 0.7 * speed + 0.3 * capacity
        n = min(capacity, sizes[i] - partial[i])
        need = sum(e.size for e in saved.values()) + sum(partial.values()) + n - budget
        if need > 0:
            for e in victims(list(saved.values()), cache, t, rng):
                del saved[e.key]
                speculative.pop(e.key, None)
                evicted += 1
                need -= e.size
                if need <= 0:
                    break
        if need > 0:
            for j in sorted(
                [k for k, v in partial.items() if v and k != i],
                key=lambda j: turns.get(j, -1),
            ):
                lost += partial[j]
                need -= partial[j]
                partial[j] = 0
                speculative.pop(j, None)
                if need <= 0:
                    break
        assert need <= 0
        upstream += n
        partial[i] += n
        if i not in pending:
            forecast_bytes += n
            speculative[i] += n
        if partial[i] == sizes[i]:
            partial[i] = 0
            saved[i] = Entry(i, sizes[i], t + 1, t + 1, 0, 1 + i % 3, probs[i])
            for user, release, due in pending.pop(i, []):
                outstanding.discard((i, user))
                finish(user, release, due, t + 1)
                baseline += sizes[i]
            all_timely += sum(t + 1 <= due <= stop for due in repeats.pop(i, []))
            last = None
    total = sum(arrivals.values())
    if timeline is not None:
        timeline.append(
            {
                "second": stop - START,
                "served": len(waits),
                "timely": all_timely,
                "queued": len(pending),
                "bytes": upstream,
            }
        )
    shares = [completed[u] / arrivals[u] for u in arrivals]
    fair = (
        sum(shares) ** 2 / (len(shares) * sum(v * v for v in shares))
        if any(shares)
        else None
    )
    return {
        **(
            {
                "duplicates": repeated,
                "arrival_timely": all_timely,
                "arrival_eligible": all_eligible,
                "arrival_rate": all_timely / all_eligible if all_eligible else None,
            }
            if merge_pending
            else {}
        ),
        "scenario": config["name"],
        "seed": trace["seed"],
        "scheduler": scheduler,
        "cache": cache,
        "prefetch": prefetch,
        "resume": resume,
        "omit": omit,
        "requests": total,
        "delivered": len(waits),
        "users": len(completed),
        "timely": timely,
        "eligible": eligible,
        "deadline": timely / eligible if eligible else None,
        "hit": hits / total if total else None,
        "byte_hit": hit_bytes / offered if offered else None,
        "upstream": upstream,
        "savings": 1 - upstream / baseline if baseline else None,
        "lost": lost,
        "evictions": evicted,
        "wait": fmean(waits) if waits else None,
        "median": median(waits) if waits else None,
        "p95": sorted(waits)[ceil(0.95 * len(waits)) - 1] if waits else None,
        "fairness": fair,
        "unfinished": total - len(waits),
        "starved": sum(stop - q[1] >= 120 for qs in pending.values() for q in qs),
        "prefetched": forecast_bytes,
        "wasted": forecast_bytes - useful_prefetch,
    }
