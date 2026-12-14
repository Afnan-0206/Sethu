from copy import deepcopy

from intelligence.models import fit
from intelligence.retrieval import LocalSearch
from simulator.traces import generate


def test_unseen_future():
    trace = generate(
        {
            "name": "Synthetic",
            "rate": 100,
            "users": 10,
            "availability": 0.5,
            "window": 0,
        },
        11,
    )
    first, _ = fit(trace["blocks"], trace["rates"])
    changed = deepcopy(trace["blocks"])
    changed[-2] = [45] * 24
    second, _ = fit(changed, trace["rates"])
    assert second[:-1] == first[:-1]


def test_related():
    search = LocalSearch()
    search.build(
        [
            {"title": title, "body": body, "page": 1, "resource": i}
            for i, (title, body) in enumerate(
                [
                    ("Operating systems", "round robin scheduler process"),
                    ("Routing", "router network protocol"),
                    ("Sorting", "quicksort pivot array"),
                    ("Calculus", "derivatives algebra"),
                ]
            )
        ]
    )
    assert search.lookup("scheduler")[0]["resource"] == 0
    assert not search.lookup("nonexistentterm")
