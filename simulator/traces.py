from random import Random

BLOCK = 30
BLOCKS = 100
START = BLOCK * 80
COUNT = 24


def generate(config, seed):
    rng = Random(seed)
    name = config["name"]
    sizes = [
        rng.randint(4, 100) * (90000 if name == "Large files" else 28000)
        for i in range(COUNT)
    ]
    arrivals = []
    rates = []
    blocks = [[0] * COUNT for _ in range(BLOCKS)]
    for t in range(BLOCK * BLOCKS):
        prob = config["availability"]
        window = config["window"]
        online = (
            (t - START - window // 2) % round(window / prob) < window
            if window
            else rng.random() < prob
        )
        rates.append(round(config["rate"] * rng.uniform(0.65, 1.35)) if online else 0)
        shift = (t // (90 if name == "Shifting topics" else 360) * 4) % COUNT
        group = []
        if rng.random() < 0.32:
            key = (int(COUNT * rng.random() ** 3) + shift) % COUNT
            for user in rng.sample(
                range(config["users"]), rng.randint(1, 12 if name == "Exam rush" else 4)
            ):
                due = rng.randint(4, 20 if name == "Tight deadlines" else 100)
                group.append([key, user, t + due])
                blocks[t // BLOCK][key] += 1
        arrivals.append(group)
    return {
        "config": config,
        "seed": seed,
        "sizes": sizes,
        "arrivals": arrivals,
        "rates": rates,
        "blocks": blocks,
    }
