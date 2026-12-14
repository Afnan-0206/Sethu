"""Reconstruct V2-minus-benefit pairs from the raw CSV and quantify seed variation."""

import csv
from collections import defaultdict
from pathlib import Path
from random import Random
from statistics import fmean, stdev

from simulator.validation import scenarios


def pairs(rows):
    by_key = defaultdict(dict)
    for row in rows:
        policy = row["scheduler"]
        if policy not in ("benefit", "adaptive_v2"):
            continue
        key = (row["name"], int(row["seed"]))
        if policy in by_key[key]:
            raise ValueError(f"Repeated policy for {key}")
        by_key[key][policy] = row
    out = {}
    for key, pair in by_key.items():
        if len(pair) != 2:
            raise ValueError(f"Missing policy for {key}")
        a, b = pair["adaptive_v2"], pair["benefit"]
        for field in ("trace", "arrival_eligible", "cache", "resume", "prefetch"):
            if a[field] != b[field]:
                raise ValueError(f"Unpaired {field} for {key}")
        out[key] = 100 * (float(a["arrival_rate"]) - float(b["arrival_rate"]))
    return out


def main():
    with Path("simulator/reports/v2/results.csv").open(newline="") as file:
        delta = pairs(csv.DictReader(file))
    names = [name for name, _ in scenarios()]
    seeds = range(101, 126)
    if set(delta) != {(n, s) for n in names for s in seeds}:
        raise ValueError("Unexpected validation grid")
    # A seed is shared by all 25 configurations. Resample whole columns.
    means = [fmean(delta[n, s] for n in names) for s in seeds]
    rng = Random(20261214)
    bootstrap = sorted(fmean(rng.choices(means, k=len(means))) for _ in range(10000))
    print("V2 minus benefit per byte in percentage points")
    print(f"Mean {fmean(means):.4f}, seed SD {stdev(means):.4f}")
    print(f"95% percentile interval [{bootstrap[249]:.4f}, {bootstrap[9749]:.4f}]")
    for family in sorted({n.split(" / ")[0] for n in names}):
        values = [
            v for (name, _), v in delta.items() if name.startswith(family + " / ")
        ]
        print(
            f"{family:10} {len(values)} {fmean(values):+.4f} {sum(v < 0 for v in values)} losses"
        )


if __name__ == "__main__":
    main()
