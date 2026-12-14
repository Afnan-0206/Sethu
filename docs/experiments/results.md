# Experiment record • SETHU 0.2.0

Generated from 1,050 synthetic replays of 50 traces and a separate loopback test. See the [method and limits](method.md).

## Simulated deadline fulfillment

![Simulated on-time availability](deadline.svg)

| Variant | Mean | Median | SD (pp) | Mean p95 wait (s) | Unfinished | Old unfinished | Byte hit | Upstream MB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fcfs | 53.00% | 43.52% | 27.65 | 212.66 | 63.94 | 27.44 | 31.81% | 65.70 |
| sjf | 64.74% | 63.47% | 23.15 | 159.46 | 84.58 | 59.24 | 32.71% | 65.24 |
| edf | 55.02% | 49.03% | 27.39 | 209.78 | 64.66 | 28.14 | 32.20% | 65.95 |
| priority | 54.52% | 49.68% | 28.31 | 197.62 | 122.70 | 89.96 | 33.23% | 65.88 |
| demand | 66.09% | 60.40% | 21.56 | 172.24 | 45.04 | 21.08 | 35.99% | 65.71 |
| benefit | 69.87% | 67.57% | 19.89 | 166.24 | 38.76 | 17.36 | 36.74% | 65.27 |
| round_robin | 32.33% | 16.35% | 35.13 | 204.68 | 258.24 | 192.76 | 14.34% | 67.08 |
| adaptive | 57.36% | 48.29% | 27.61 | 212.46 | 62.96 | 26.74 | 31.94% | 65.59 |
| Cache fifo | 54.14% | 41.99% | 28.63 | 218.48 | 67.02 | 27.24 | 27.68% | 67.08 |
| Cache lfu | 56.42% | 49.16% | 28.63 | 214.14 | 64.84 | 28.84 | 30.20% | 65.42 |
| Cache random | 54.69% | 43.01% | 28.72 | 217.46 | 68.88 | 28.54 | 28.43% | 66.75 |
| Cache size | 57.09% | 50.93% | 27.60 | 215.70 | 58.64 | 25.92 | 25.48% | 68.84 |
| Cache adaptive | 57.58% | 52.27% | 28.06 | 213.22 | 60.94 | 27.00 | 30.58% | 65.58 |
| Prefetch popular | 57.97% | 48.29% | 27.39 | 212.30 | 61.38 | 25.60 | 32.48% | 66.20 |
| Prefetch ml | 57.91% | 48.29% | 27.46 | 211.92 | 61.24 | 25.88 | 32.64% | 65.87 |
| Restart | 37.32% | 30.67% | 30.76 | 218.35 | 265.80 | 197.18 | 21.24% | 73.66 |
| Without prediction | 57.28% | 48.29% | 27.60 | 212.78 | 62.34 | 26.36 | 31.81% | 65.59 |
| Without deadline | 57.23% | 46.33% | 27.28 | 215.26 | 64.30 | 28.56 | 32.56% | 65.61 |
| Without aging | 56.92% | 45.59% | 27.78 | 214.28 | 64.38 | 27.26 | 32.19% | 65.58 |
| Without completion | 57.01% | 47.42% | 27.56 | 214.32 | 63.28 | 27.00 | 32.31% | 65.50 |
| Without fairness | 68.69% | 66.20% | 21.21 | 184.76 | 45.90 | 23.16 | 35.98% | 65.55 |

Across 50 paired workloads, benefit per byte beat adaptive on 39, tied on 6 and lost on 5. The mean paired difference was 12.51 percentage points.

## Synthetic prediction results

| Method | Precision | Recall | F1 | Precision @ 3 |
| --- | ---: | ---: | ---: | ---: |
| logistic | 0.3651 | 0.4523 | 0.4007 | 0.5173 |
| recent | 0.3127 | 0.6689 | 0.4258 | 0.5190 |
| history | 0.2937 | 0.7287 | 0.4173 | 0.4387 |

Median logistic model fit took 8.248 ms. Median batch prediction took 1.124 ms per trace including validation and test rows.

One-step capacity MAE in bytes per second was last 95,497, moving 81,790, ewma 81,190, ridge 82,944.

- popular prefetch left 274,418 mean speculative bytes without subsequent demand.
- ml prefetch left 77,280 mean speculative bytes without subsequent demand.

## Measured loopback reads

Python 3.14.4 on Linux-6.6.87.2-microsoft-standard-WSL2-x86_64-with-glibc2.43. One generated 1 MiB file. Medians of three bursts at each load. No physical clients.

| Clients | Batched MiB/s | Batched p50 ms | Batched p95 ms | Immediate MiB/s | Immediate p95 ms |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 34.27 | 28.62 | 28.62 | 26.56 | 36.92 |
| 5 | 34.61 | 125.02 | 139.26 | 26.50 | 159.75 |
| 10 | 36.87 | 241.46 | 260.01 | 25.54 | 350.02 |
| 25 | 32.60 | 654.14 | 698.00 | 26.05 | 900.56 |
| 50 | 33.54 | 1239.74 | 1373.40 | 27.36 | 1670.58 |
| 100 | 32.52 | 2625.19 | 2798.97 | 24.52 | 3478.41 |
