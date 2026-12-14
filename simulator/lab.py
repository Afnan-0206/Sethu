"""Bounded, reproducible experiments independent of application storage and ML packages."""

import json
from hashlib import sha256
from random import Random
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.policies import EVICTIONS, SCHEDULERS

from .replay import replay
from .traces import BLOCK, COUNT, START

SECONDS = 600


class Scenario(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    seed: int = Field(default=42, ge=0, le=2**31 - 1)
    mbps: float = Field(default=2, ge=0.1, le=50, allow_inf_nan=False)
    users: int = Field(default=50, ge=1, le=250)
    storage: int = Field(default=12, ge=1, le=256)
    file_mib: int = Field(default=4, ge=1, le=32)
    availability: int = Field(default=65, ge=0, le=100)
    pattern: Literal["random", "periodic", "bursty"] = "periodic"
    interval: int = Field(default=60, ge=10, le=300)
    deadline: int = Field(default=90, ge=5, le=240)
    requests: int = Field(default=18, ge=1, le=60)
    popularity: int = Field(default=3, ge=1, le=6)
    resume: bool = True
    cache: str = "lru"
    policies: list[str] = Field(
        default_factory=lambda: ["benefit", "adaptive_v2", "adaptive", "edf", "fcfs"],
        min_length=2,
        max_length=9,
    )

    @model_validator(mode="after")
    def known_names(self):
        if (
            self.cache not in EVICTIONS
            or len(set(self.policies)) != len(self.policies)
            or not set(self.policies).issubset(SCHEDULERS)
        ):
            raise ValueError("Choose a known cache and distinct scheduling policies.")
        return self


def generate_lab(c: Scenario) -> dict:
    files, link, load = (Random(f"{c.seed}:{key}") for key in ("files", "link", "load"))
    sizes = [files.randint(65536, c.file_mib * 1048576) for _ in range(COUNT)]
    arrivals = [[] for _ in range(START)]
    rates = [0] * START
    for tick in range(SECONDS):
        draw = link.randrange(100)
        jitter = link.uniform(0.75, 1.25)
        online = draw < c.availability
        if c.pattern == "periodic":
            online = tick % c.interval < round(c.interval * c.availability / 100)
        elif c.pattern == "bursty":
            if tick % 10 == 0:
                window = online
            online = window
        rates.append(round(c.mbps * 125000 * jitter) if online else 0)
        group = []
        if load.randrange(60) < c.requests:
            key = (
                int(COUNT * load.random() ** c.popularity) + 4 * (tick // 180)
            ) % COUNT
            for user in load.sample(range(c.users), load.randint(1, min(4, c.users))):
                due = START + tick + load.randint(5, c.deadline)
                group.append([key, user, due])
        arrivals.append(group)
    return {
        "sizes": sizes,
        "rates": rates,
        "arrivals": arrivals,
        "seed": c.seed,
        "config": {"name": c.pattern, "budget": c.storage * 1048576},
        "blocks": [[0] * COUNT] * ((START + SECONDS) // BLOCK),
    }


def compare(c: Scenario) -> dict:
    trace = generate_lab(c)
    rates = trace["rates"][START:]
    bins = [round(sum(rates[t : t + 10]) / 10) for t in range(0, SECONDS, 10)]
    results = []
    for policy in c.policies:
        timeline = []
        run = replay(
            trace,
            [[0] * COUNT] * (SECONDS // BLOCK),
            scheduler=policy,
            cache=c.cache,
            resume=c.resume,
            merge_pending=True,
            timeline=timeline,
        )
        results.append({**run, "timeline": timeline})
    return {
        "config": c.model_dump(),
        "synthetic": True,
        "duration": SECONDS,
        "trace": sha256(json.dumps(trace, sort_keys=True).encode()).hexdigest(),
        "arrivals": sum(map(len, trace["arrivals"])),
        "online": sum(bool(r) for r in rates),
        "capacity": bins,
        "oversize": sum(n > c.storage * 1048576 for n in trace["sizes"]),
        "results": results,
    }
