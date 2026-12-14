import json
from pathlib import Path

from simulator.replay import replay
from simulator.traces import BLOCK, BLOCKS, COUNT, START, generate


def workload():
    config = json.loads((Path(__file__).parents[1] / "scenarios.json").read_text())[3]
    return generate(config, 42)


def test_deterministic():
    left = workload()
    right = workload()
    scores = [[0.7] * COUNT for _ in range(BLOCKS - START // BLOCK)]
    assert left == right
    a = replay(left, scores, prefetch="ml", cache="random")
    b = replay(right, scores, prefetch="ml", cache="random")
    assert a == b
    assert left == right
    assert 0 <= a["wasted"] <= a["prefetched"] <= 2000000
    assert a["timely"] <= a["eligible"] <= a["requests"]
    assert a["unfinished"] + a["delivered"] == a["requests"]


def test_hand_computed():
    t = workload()
    t["sizes"][0] = 300
    t["rates"] = [0] * START + [100, 0, 100, 100]
    t["arrivals"] = [[] for _ in range(START)] + [
        [[0, 1, START + 3]],
        [[0, 2, START + 4]],
        [],
        [],
    ]
    a = replay(t, [[0] * COUNT])
    assert a["requests"] == a["delivered"] == 2
    assert a["timely"] == 1 and a["savings"] == 0.5
    assert a["hit"] == 0
    b = replay(t, [[0] * COUNT], resume=False)
    assert b["lost"] == 100 and b["unfinished"] == 2 and b["savings"] is None


def test_no_lookups():
    t = workload()
    t["arrivals"] = [[] for _ in t["arrivals"]]
    outcome = replay(t, [[0] * COUNT] * 20)
    assert outcome["deadline"] is None and outcome["hit"] is None
    assert outcome["upstream"] == 0
