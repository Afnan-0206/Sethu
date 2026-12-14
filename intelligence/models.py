"""Fit once per synthetic trace. Rows are strictly time ordered."""

import time
from math import sqrt
from statistics import fmean

from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import f1_score, precision_score, recall_score


def features(hist, i):
    return [
        hist[-1][i],
        sum(b[i] for b in hist[-4:]) / 4,
        sum(b[i] for b in hist[-12:]) / 12,
        int(hist[-1][i] > 0),
    ]


def fit(blocks, bandwidth):
    train = int(len(blocks) * 0.6)
    validation = int(len(blocks) * 0.8)
    n = len(blocks[0])
    x = []
    y = []
    for b in range(12, len(blocks)):
        for i in range(n):
            x.append(features(blocks[:b], i))
            y.append(int(blocks[b][i] > 0))
    end = (train - 12) * n
    test = (validation - 12) * n
    start = time.perf_counter()
    model = LogisticRegression(random_state=0, max_iter=200).fit(x[:end], y[:end])
    fit_ms = 1000 * (time.perf_counter() - start)
    start = time.perf_counter()
    pred = model.predict_proba(x[end:])[:, 1]
    infer_ms = 1000 * (time.perf_counter() - start)
    threshold = max(
        [0.25, 0.5, 0.75],
        key=lambda p: f1_score(y[end:test], pred[: test - end] >= p, zero_division=0),
    )
    p = pred[test - end :]
    outcome = y[test:]
    metrics = {"train_ms": fit_ms, "inference_ms": infer_ms, "threshold": threshold}
    for name, score, cut in [
        ("logistic", p, threshold),
        ("recent", [a[1] for a in x[test:]], 0.5),
        ("history", [a[2] for a in x[test:]], 0.5),
    ]:
        label = [v >= cut for v in score]
        top = []
        for j in range(0, len(outcome), n):
            ids = sorted(range(j, j + n), key=lambda k: -score[k])[:3]
            top.extend(outcome[k] for k in ids)
        metrics[name] = {
            "f1": f1_score(outcome, label, zero_division=0),
            "precision": precision_score(outcome, label, zero_division=0),
            "recall": recall_score(outcome, label, zero_division=0),
            "precision_at_3": fmean(top),
        }
    # One-step ahead throughput. The current observation only updates the next row.
    rows = []
    ewma = bandwidth[0]
    for i in range(1, len(bandwidth)):
        rows.append([bandwidth[i - 1], fmean(bandwidth[max(i - 5, 0) : i]), ewma])
        ewma = 0.3 * bandwidth[i] + 0.7 * ewma
    a = int(len(bandwidth) * 0.6) - 1
    b = int(len(bandwidth) * 0.8) - 1
    reg = Ridge().fit(rows[:a], bandwidth[1 : a + 1])
    for name, values in zip(
        ["last", "moving", "ewma", "ridge"],
        [*[list(col) for col in zip(*rows[b:])], reg.predict(rows[b:])],
    ):
        errors = [v - y for v, y in zip(values, bandwidth[b + 1 :], strict=True)]
        metrics[name] = {
            "mae": fmean(map(abs, errors)),
            "rmse": sqrt(fmean(e * e for e in errors)),
        }
    return p.reshape(-1, n).tolist(), metrics
