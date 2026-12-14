"""Regenerate the human-readable evidence from local raw outputs."""

import json
from pathlib import Path
from statistics import fmean, median

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "simulator/reports"
OUT = ROOT / "docs/experiments"


def write():
    OUT.mkdir(exist_ok=True)
    report = json.loads((SOURCE / "summary.json").read_text())
    raw = json.loads((SOURCE / "results.json").read_text())
    models = json.loads((SOURCE / "models.json").read_text())
    loop = json.loads((ROOT / "var/loopback.json").read_text())
    scores = report["scores"]
    lines = [
        "# Experiment record • SETHU 0.2.0",
        "",
        f"Generated from {report['runs']:,} synthetic replays of {report['traces']} traces and a separate loopback test. See the [method and limits](method.md).",
        "",
        "## Simulated deadline fulfillment",
        "",
        "![Simulated on-time availability](deadline.svg)",
        "",
        "| Variant | Mean | Median | SD (pp) | Mean p95 wait (s) | Unfinished | Old unfinished | Byte hit | Upstream MB |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    bars = []
    for idx, (name, g) in enumerate(scores.items()):
        d = g["deadline"]
        lines.append(
            f"| {name} | {d['mean']:.2%} | {d['median']:.2%} | {(d['sd'] or 0) * 100:.2f} | {g['p95']['mean']:.2f} | {g['unfinished']['mean']:.2f} | {g['starved']['mean']:.2f} | {g['byte_hit']['mean']:.2%} | {g['upstream']['mean'] / 1e6:.2f} |"
        )
        if idx < 8:
            y = 76 + idx * 39
            width = 490 * d["mean"]
            color = "#6246d9" if name == "benefit" else "#227d72"
            bars.append(
                f'<text x="26" y="{y + 16}">{name}</text><rect x="168" y="{y}" width="{width:.2f}" height="22" rx="4" fill="{color}"/><text x="{183 + width}" y="{y + 16}">{d["mean"]:.2%}</text>'
            )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 750 404"><rect width="750" height="404" rx="14" fill="#f6f7fb"/><g fill="#22223e" font-size="15" font-family="sans-serif"><text x="26" y="39" font-weight="700" font-size="19">Requests available by deadline · synthetic trace means</text>'
        + "".join(bars)
        + "</g></svg>"
    )
    (OUT / "deadline.svg").write_text(svg + "\n")
    groups = {}
    for row in raw:
        if (
            row["cache"] == "lru"
            and row["prefetch"] == "off"
            and row["resume"]
            and not row["omit"]
        ):
            groups.setdefault((row["scenario"], row["seed"]), {})[row["scheduler"]] = (
                row["deadline"]
            )
    delta = [v["benefit"] - v["adaptive"] for v in groups.values()]
    lines += (
        "",
        f"Across {len(delta)} paired workloads, benefit per byte beat adaptive on {sum(d > 0 for d in delta)}, tied on {sum(d == 0 for d in delta)} and lost on {sum(d < 0 for d in delta)}. The mean paired difference was {100 * fmean(delta):.2f} percentage points.",
        "",
        "## Synthetic prediction results",
        "",
        "| Method | Precision | Recall | F1 | Precision @ 3 |",
        "| --- | ---: | ---: | ---: | ---: |",
    )
    for name in report["f1"]:
        lines.append(
            "| "
            + name
            + " | "
            + " | ".join(
                f"{fmean(m[name][col] for m in models):.4f}"
                for col in ("precision", "recall", "f1", "precision_at_3")
            )
            + " |"
        )
    lines.extend(
        [
            "",
            f"Median logistic model fit took {median(m['train_ms'] for m in models):.3f} ms. Median batch prediction took {median(m['inference_ms'] for m in models):.3f} ms per trace including validation and test rows.",
            "",
            "One-step capacity MAE in bytes per second was "
            + ", ".join(f"{k} {v:,.0f}" for k, v in report["mae"].items())
            + ".",
            "",
        ]
    )
    for k in ("popular", "ml"):
        lines.append(
            f"- {k} prefetch left {scores['Prefetch ' + k]['wasted']['mean']:,.0f} mean speculative bytes without subsequent demand."
        )
    lines.extend(
        [
            "",
            "## Measured loopback reads",
            "",
            f"Python {loop['python']} on {loop['platform']}. One generated 1 MiB file. Medians of three bursts at each load. No physical clients.",
            "",
            "| Clients | Batched MiB/s | Batched p50 ms | Batched p95 ms | Immediate MiB/s | Immediate p95 ms |",
            "| ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    immediate = json.loads((ROOT / "var/immediate.json").read_text())
    for n in (1, 5, 10, 25, 50, 100):
        runs = [r for r in loop["runs"] if r["clients"] == n]
        previous = [r for r in immediate["runs"] if r["clients"] == n]
        lines.append(
            f"| {n} | "
            + " | ".join(
                f"{median(r[k] for r in runs):.2f}"
                for k in ("mib_per_second", "p50_ms", "p95_ms")
            )
            + " | "
            + " | ".join(
                f"{median(r[k] for r in previous):.2f}"
                for k in ("mib_per_second", "p95_ms")
            )
            + " |"
        )
    (OUT / "results.md").write_text("\n".join(lines) + "\n")
    print(lines[-1])


if __name__ == "__main__":
    write()
