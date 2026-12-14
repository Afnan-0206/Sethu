"""Small self-authored relevance check. Overlap with the corpus is deliberate."""

import json
import tempfile
import time
from pathlib import Path
from statistics import median

import psutil

from backend.demo import seed
from backend.search import find
from backend.store import ROOT, Store
from intelligence.retrieval import LocalSearch

queries = [
    ("round robin process", "CPU scheduling"),
    ("TCP byte stream", "Computer networks"),
    ("shortest path vertices", "Graph algorithms"),
    ("database query plans", "Database indexing"),
    ("virtual address offset", "Memory management"),
    ("conditional probability", "Probability for ML"),
    ("representation validator ETag", "HTTP & caching"),
    ("knapsack capacity", "Dynamic programming"),
    ("multiplying matrix", "Linear algebra"),
    ("which program runs first", "CPU scheduling"),
    ("pick the next task", "CPU scheduling"),
    ("continue fetching after disconnection", "HTTP & caching"),
]


def benchmark(base):
    store = Store(base)
    fixture = seed(store)
    search = LocalSearch()
    rows = []
    for k, body in fixture.files.items():
        row = store.rows(
            "select id,title from resources where source=?", fixture.url + k
        )[0]
        rows.append(
            {
                "resource": row["id"],
                "title": row["title"],
                "body": body[:8000].decode("utf-8", "ignore"),
                "page": 1,
            }
        )
        store.path(row["id"]).write_bytes(body)
        with store.db:
            store.finish(row["id"])
    fixture.close()
    process = psutil.Process()
    report = {}
    for mode in ("fts", "latent"):
        before = process.memory_info().rss
        start = time.perf_counter()
        if mode == "fts":
            with store.db:
                store.db.executemany(
                    "insert into pages values(?,?,?)",
                    [(r["resource"], 1, r["body"]) for r in rows],
                )

            def rank(q):
                return find(store, q)
        else:
            search.build(rows)
            rank = search.lookup
        elapsed = time.perf_counter() - start
        memory = process.memory_info().rss - before
        correct = 0
        timings = []
        misses = []
        for query, answer in queries:
            for repeat in range(5):
                start = time.perf_counter()
                results = rank(query)
                timings.append(1000 * (time.perf_counter() - start))
            if results and results[0]["title"] == answer:
                correct += 1
            else:
                misses.append(query)
        report[mode] = {
            "build_seconds": elapsed,
            "rss_delta": memory,
            "median_ms": median(timings),
            "hits": correct,
            "queries": len(queries),
            "missed": misses,
        }
    store.close()
    return report


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        results = benchmark(Path(folder))
        print(results)
        (ROOT / "var/search.json").write_text(json.dumps(results, indent=2))
