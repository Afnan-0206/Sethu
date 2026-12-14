"""Frozen V2 comparison. Run with python -m simulator.validation."""

import csv
import json
from pathlib import Path
from statistics import fmean, median

from backend.policies import SCHEDULERS

from .lab import Scenario, compare


def scenarios():
    for name, values in [
        ("Slow", {"mbps": 0.512, "pattern": "random", "availability": 85}),
        ("Campus", {"mbps": 10, "availability": 100, "requests": 40}),
        ("Windows", {"mbps": 3, "interval": 120, "availability": 25}),
        ("Outages", {"mbps": 1.5, "pattern": "bursty", "availability": 55}),
        ("Exams", {"mbps": 2, "requests": 48, "deadline": 20}),
    ]:
        for profile, changes in [
            ("standard", {}),
            ("uniform", {"popularity": 1}),
            ("large", {"file_mib": 12}),
            ("constrained", {"storage": 4}),
            ("crowded", {"users": 250, "popularity": 5}),
        ]:
            yield name + " / " + profile, values | changes


def main():
    dest = Path(__file__).parent / "reports/v2"
    dest.mkdir(exist_ok=True, parents=True)
    records = []
    for scenario, config in scenarios():
        for seed in range(101, 126):
            result = compare(Scenario(**config, seed=seed, policies=list(SCHEDULERS)))
            for row in result["results"]:
                records.append(
                    {
                        "name": scenario,
                        "trace": result["trace"],
                        **{k: v for k, v in row.items() if k != "timeline"},
                    }
                )
    with (dest / "results.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    metrics = {}
    for policy in SCHEDULERS:
        rows = [r for r in records if r["scheduler"] == policy]
        metrics[policy] = {
            key: fmean(r[key] for r in rows if r[key] is not None)
            for key in (
                "arrival_rate",
                "deadline",
                "starved",
                "unfinished",
                "upstream",
                "fairness",
                "users",
            )
        }
    pairs = {}
    for row in records:
        pairs.setdefault((row["name"], row["seed"]), {})[row["scheduler"]] = row[
            "arrival_rate"
        ]
    diffs = [p["adaptive_v2"] - p["benefit"] for p in pairs.values()]
    report = {
        "runs": len(records),
        "pairs": len(diffs),
        "metrics": metrics,
        "wins": sum(d > 0 for d in diffs),
        "ties": diffs.count(0),
        "losses": sum(d < 0 for d in diffs),
        "mean_difference": fmean(diffs),
        "median_difference": median(diffs),
    }
    (dest / "summary.json").write_text(json.dumps(report, indent=2))
    print(
        len(records),
        "replays",
        report["wins"],
        "wins",
        report["ties"],
        "ties",
        report["losses"],
        "losses",
    )
    for key, val in metrics.items():
        print(key, round(val["arrival_rate"], 5), round(val["starved"], 2))


if __name__ == "__main__":
    main()
