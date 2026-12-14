import pytest
from pydantic import ValidationError

from backend.policies import SCHEDULERS, Job, order, rank
from scripts.paired import pairs
from simulator.lab import Scenario, compare, generate_lab
from simulator.replay import replay
from simulator.traces import COUNT, START


@pytest.mark.parametrize(
    "bad",
    [
        {"users": 251},
        {"users": False},
        {"deadline": 0},
        {"interval": 0},
        {"seed": -1},
        {"pattern": "invalid"},
        {"cache": "none"},
        {"policies": ["fcfs"] * 2},
        {"policies": ["bad", "edf"]},
        {"mbps": float("nan")},
        {"url": "any"},
    ],
)
def test_bounds(bad):
    with pytest.raises(ValidationError):
        Scenario(**bad)


def test_paired_comparison_rejects_unmatched_evidence():
    sample = compare(Scenario(policies=["benefit", "adaptive_v2"]))
    a, b = [r | {"trace": sample["trace"], "name": "pilot"} for r in sample["results"]]
    assert pairs([b, a])[("pilot", 42)] == pytest.approx(
        100 * (b["arrival_rate"] - a["arrival_rate"])
    )
    for bad in (
        [a],
        [a, a],
        [a, b | {"trace": "other"}],
        [a, b | {"arrival_eligible": 0}],
    ):
        with pytest.raises(ValueError):
            pairs(bad)


def test_frozen_workload():
    left = compare(Scenario(policies=list(SCHEDULERS)))
    right = compare(Scenario(policies=list(reversed(SCHEDULERS))))
    assert left["trace"] == right["trace"]
    assert left["results"] == right["results"][::-1]
    assert len({r["arrival_eligible"] for r in left["results"]}) == 1
    for row in left["results"]:
        assert row["requests"] + row["duplicates"] == left["arrivals"]
        assert row["timeline"][-1]["bytes"] == row["upstream"]
        assert row["timeline"][-1]["timely"] == row["arrival_timely"]
        assert len(row["timeline"]) == 61
        assert row["delivered"] + row["unfinished"] == row["requests"]


def test_deduplication_preserves_original_deadline():
    trace = generate_lab(Scenario())
    trace["sizes"][0] = 300
    trace["rates"] = [0] * START + [100] * 3
    trace["arrivals"] = [[]] * START + [[[0, 1, START + 2]], [[0, 1, START + 3]], []]
    row = replay(trace, [[0] * COUNT], merge_pending=True)
    assert row["requests"] == 1 and row["duplicates"] == 1
    assert row["deadline"] == 0 and row["arrival_rate"] == 0.5


@pytest.mark.parametrize("pattern", ["periodic", "random", "bursty"])
def test_complete_outage(pattern):
    data = compare(Scenario(pattern=pattern, users=1, availability=0, requests=60))
    assert data["online"] == 0 and data["arrivals"] == 600
    assert all(
        r["upstream"] == 0 and r["arrival_rate"] == 0 and r["fairness"] is None
        for r in data["results"]
    )


def test_saturated_aging_and_nonfinite_speed():
    old = Job("old", 0, 1000000, (3,))
    fresh = Job("fresh", 400, 1000, (500, 500))
    assert order([old, fresh], "adaptive_v2", 400, 100)[0] == fresh
    assert (
        rank(old, "adaptive_v2", 400, None)[0] == rank(old, "adaptive_v2", 900, None)[0]
    )
    for speed in (0, None, float("inf"), float("nan")):
        assert rank(fresh, "adaptive_v2", 400, speed) == rank(
            fresh, "adaptive_v2", 400, None
        )


def test_v2_rewards_feasible_urgency():
    soon = Job("soon", 1, 100, (11,))
    late = Job("late", 1, 100, (9,))
    flexible = Job("flexible", 1, 100, (None,))
    assert order([late, flexible, soon], "adaptive_v2", 1, 10) == [soon, flexible, late]
