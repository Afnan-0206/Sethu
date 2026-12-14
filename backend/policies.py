"""Pure online decisions, shared by the real queue and virtual-time replay."""

import math
from dataclasses import dataclass
from random import Random
from statistics import fmean, pstdev

SCHEDULERS = (
    "fcfs",
    "sjf",
    "edf",
    "priority",
    "demand",
    "benefit",
    "round_robin",
    "adaptive",
    "adaptive_v2",
)
EVICTIONS = ("fifo", "lru", "lfu", "random", "size", "adaptive")


@dataclass(frozen=True)
class Job:
    key: str
    first: float
    remaining: int
    deadlines: tuple[float | None, ...]
    priority: int = 1
    last_turn: float = -1
    forecast: float = 0
    restart: int = 0


def rank(
    job: Job,
    policy: str,
    now: float,
    speed: float | None,
    aging: float = 300,
    omit: str = "",
) -> tuple[float, ...]:
    demand = len(job.deadlines)
    cost = max(1, job.remaining + (0 if omit == "restart" else job.restart))
    due = min((d for d in job.deadlines if d is not None), default=math.inf)
    age = max(0, now - job.first)
    if policy == "adaptive_v2":
        # Both boosts saturate so one overdue job cannot monopolize dispatch.
        eta = cost / speed if speed and speed > 0 and math.isfinite(speed) else None

        def credit(deadline: float | None) -> float:
            if deadline is None:
                return 1.0
            slack = deadline - now
            if slack <= 0:
                return 0.25
            if eta is None:
                return 1.0
            if eta > slack:
                return 0.25 + 0.75 * slack / eta
            return 1.0 + 0.5 * eta / slack

        boost = 1.0 + 0.35 * min(1.0, age / 120.0)
        value = sum(credit(d) for d in job.deadlines)
        return (-value * boost / cost, job.first)
    if policy == "adaptive":
        # A smooth urgency estimate, not a calibrated probability.
        eta = cost / speed if speed and speed > 0 else None

        def weight(d: float | None) -> float:
            if d is None or eta is None or omit == "deadline":
                return 1.0
            slack = d - now
            if slack <= 0:
                return 0.05
            feasible = 1 if omit == "completion" else min(1, slack / eta)
            return feasible * (1 + min(1, eta / slack))

        value = sum(map(weight, job.deadlines)) + (
            0.15 * job.forecast if omit != "prediction" else 0
        )
        score = (
            value
            * (1 + 0.1 * job.priority)
            * (1 + (age / aging if omit != "aging" else 0))
            / math.sqrt(cost)
        )
        if age >= aging and omit != "fairness":
            return (-1, job.first)
        return (0, -score, job.first)
    scores = {
        "fcfs": job.first,
        "sjf": job.remaining,
        "edf": due,
        "priority": -job.priority,
        "demand": -demand,
        "benefit": -demand / cost,
        "round_robin": job.last_turn,
    }
    return (scores[policy], job.first)


def order(
    jobs: list[Job],
    policy: str,
    now: float,
    speed: float | None,
    aging: float = 300,
    omit: str = "",
) -> list[Job]:
    return sorted(jobs, key=lambda j: (rank(j, policy, now, speed, aging, omit), j.key))


@dataclass(frozen=True)
class Entry:
    key: str
    size: int
    stored: float
    used: float
    hits: int
    priority: int = 1
    forecast: float = 0


def victims(entries: list[Entry], policy: str, now: float, rng: Random) -> list[Entry]:
    def score(e: Entry) -> float:
        if policy == "random":
            return rng.random()
        if policy == "adaptive":
            return (1 + e.hits + e.priority + e.forecast) / (
                math.sqrt(max(1, e.size)) * (1 + max(0, now - e.used) / 300)
            )
        return {"fifo": e.stored, "lru": e.used, "lfu": e.hits, "size": -e.size}[policy]

    return sorted(entries, key=lambda e: (score(e), e.used, e.key))


def network(samples: list[float]) -> dict:
    if not samples:
        return {"ewma": None, "mean": None, "std": None, "p95": None}
    value = samples[0]
    for item in samples[1:]:
        value = 0.3 * item + 0.7 * value
    return {
        "ewma": value,
        "mean": fmean(samples),
        "std": pstdev(samples),
        "p95": sorted(samples)[math.ceil(0.95 * len(samples)) - 1],
    }
