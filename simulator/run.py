import argparse
import csv
import json
import platform
import sys
from collections import defaultdict
from pathlib import Path
from statistics import fmean, median, stdev

from backend.policies import EVICTIONS, SCHEDULERS

from .replay import replay
from .traces import generate

HERE = Path(__file__).parent


def benchmark(path: Path, dest: Path, seeds: int):
    from intelligence.models import fit

    dest.mkdir(parents=True, exist_ok=True)
    rows = []
    models = []
    for config in json.loads(path.read_text()):
        for seed in range(seeds):
            trace = generate(config, seed)
            (dest / f"trace-{len(models)}.json").write_text(json.dumps(trace))
            forecasts, metrics = fit(trace["blocks"], trace["rates"])
            models.append(dict(scenario=config["name"], seed=seed, **metrics))
            # Preserve the original 0.2 study and its 21 variants per trace.
            cases = [{"scheduler": p} for p in SCHEDULERS if p != "adaptive_v2"] + [
                {"cache": c} for c in EVICTIONS if c != "lru"
            ]
            cases += [{"prefetch": p} for p in ("popular", "ml")] + [{"resume": False}]
            cases += [
                {"omit": p}
                for p in ("prediction", "deadline", "aging", "completion", "fairness")
            ]
            rows.extend(replay(trace, forecasts, **case) for case in cases)
    (dest / "results.json").write_text(json.dumps(rows))
    (dest / "models.json").write_text(json.dumps(models))
    with (dest / "results.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    groups = defaultdict(list)
    for row in rows:
        if row["omit"]:
            name = "Without " + row["omit"]
        elif row["prefetch"] != "off":
            name = "Prefetch " + row["prefetch"]
        elif not row["resume"]:
            name = "Restart"
        elif row["cache"] != "lru":
            name = "Cache " + row["cache"]
        else:
            name = row["scheduler"]
        groups[name].append(row)
    summary = {}
    for name, group in groups.items():
        stats = {}
        for col in [
            "deadline",
            "users",
            "fairness",
            "hit",
            "byte_hit",
            "wait",
            "p95",
            "unfinished",
            "starved",
            "upstream",
            "lost",
            "wasted",
            "evictions",
        ]:
            values = [r[col] for r in group if r[col] is not None]
            if values:
                stats[col] = {
                    "mean": fmean(values),
                    "median": median(values),
                    "sd": stdev(values) if len(values) > 1 else None,
                }
        summary[name] = stats
    ml = {
        k: fmean(m[k]["f1"] for m in models) for k in ["logistic", "recent", "history"]
    }
    rates = {
        k: fmean(m[k]["mae"] for m in models)
        for k in ["last", "moving", "ewma", "ridge"]
    }
    output = {
        "source": "Synthetic",
        "runs": len(rows),
        "traces": len(models),
        "seeds": seeds,
        "python": sys.version.split()[0],
        "system": platform.system(),
        "scores": summary,
        "f1": ml,
        "mae": rates,
    }
    (dest / "summary.json").write_text(json.dumps(output, indent=2))
    print(len(rows), "synthetic replays", len(models), "traces")
    for name, stats in summary.items():
        print(name, round(stats["deadline"]["mean"], 4))
    print(ml, rates)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenarios", type=Path, default=HERE / "scenarios.json")
    parser.add_argument("--output", type=Path, default=HERE / "reports")
    parser.add_argument("--seeds", type=int, choices=range(1, 101), default=5)
    args = parser.parse_args()
    benchmark(args.scenarios, args.output, args.seeds)
