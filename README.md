# SETHU

**An offline-first library for intermittently connected communities.** A local pilot candidate built with C++20, Python, SQLite, React and TypeScript.

A class needs a video and tomorrow's worksheet. The connection might last five minutes. Which download should a shared laptop finish first? SETHU groups requests for approved content, resumes validated transfers and keeps ready files accessible when the origin goes offline.

![The SETHU browser library using generated local demo resources](docs/library.png)

## Explore the library

| What you want to do | Where to start |
| --- | --- |
| Find an approved resource | Search the library and inspect whether it is ready locally or on request |
| Request a download | Pick a resource, track the queue and open it after verification |
| Read during upstream loss | Open an already cached resource while the library host remains available |
| Compare scheduling approaches | Use the Experiments lab and export synthetic replay results |
| Prepare for an authorized pilot | Read the deployment checklist and run the read-only preflight |

Start with the generated demo resources. No public server, physical-device pilot or field outcome has been verified. Internet loss and loss of the host/local Wi-Fi are different events; an offline resource still needs an available host.

## Run the local demo

For an authorized physical-device trial, use the [pilot checklist](docs/deployment/pilot.md) and run the read-only `python -m scripts.pilot_preflight` check on the host.

On the prepared Windows laptop open PowerShell at the repository root.

```powershell
.\Start-Sethu.ps1
```

Open [the library](http://127.0.0.1:8787/). If the existing demo is running, use the link directly. Search for **round robin**, request a guide marked **On request**, watch the queue and open the local copy. Demo mode uses a private HTTP fixture with nine generated resources. Ordinary mode uses a separate library and only the sources approved by its operator.

For clean setup see [installation, usage and LAN preparation](docs/deployment/run.md). The Ubuntu environment builds the worker and runs the coordinator. Node builds the browser assets. From a clean root in Ubuntu with the required tools installed, use

```bash
bash scripts/setup.sh
bash scripts/check.sh
npm ci --prefix frontend
npm run build --prefix frontend
bash scripts/demo.sh
```

For the existing Windows checkout use Windows npm for both frontend commands. Use `bash scripts/setup.sh --core` for an API and worker without scikit-learn. Search falls back to SQLite FTS5. No inference service, external font server, cloud account or paid API is required at runtime.

## Try the simulation lab

Open [Experiments](http://127.0.0.1:8787/#lab) on the host. Choose **Exam rush**, run the experiment and replay **Queued resources**. Change only the bandwidth or enable another policy and rerun. Compare on-time arrivals and old waits. CSV exports the comparison and JSON includes the complete replay. Simulated activity stays separate from the library.

![Interactive policy replay with a synthetic school workload](docs/experiments/lab.png)

[Adaptive V2 validation](docs/experiments/v2.md) covered 5,625 synthetic replays. V2 raised mean on-time availability from 57.63% to 59.37% against benefit per byte. It also left more requests waiting for at least two minutes. Benefit per byte remains the live default.

## Architecture

```mermaid
flowchart LR
    B[Browser] --> A[FastAPI]
    A --> D[(SQLite)]
    A --> S[Policy functions]
    T[Seeded replay] --> S
    A --> W[Bounded C++ children]
    W --> O[Approved HTTP origin]
    W --> P[Private partials]
    P --> V[Validate and publish]
    V --> L[Local objects]
    L --> A
```

- [Transfer engine](engine/src/fetch.cpp) checks strong ETags, exact ranges, 128 KiB recovery checkpoints, size and trusted SHA-256. A full response to a range request replaces the prefix safely.
- [Coordinator and database](docs/architecture/runtime.md) share one job per version, preserve individual deadlines, reserve storage and reconcile after restart. The live default is benefit per remaining byte and LRU eviction.
- [Browser and API](docs/api/reference.md) support local reading, requests, media ranges, search, admin controls, network observations and experimental comparisons.
- [Research methods](docs/experiments/method.md) explain eight schedulers, six eviction policies, bounded simulated prefetching, demand and bandwidth models and the ablation study.

## Evidence and limitations

![Synthetic deadline results](docs/experiments/deadline.svg)

The initial 1,050 synthetic runs covered ten scenarios and five seeds each. Mean on-time availability was 69.87% for benefit per byte, 57.36% for the experimental scheduler and 53.00% for FCFS. The simulator counts availability on the host. Local loopback throughput measurements are a separate experiment with generated content. [Full report and measurements](docs/experiments/results.md) · [Related work](docs/research/prior-art.md).

Reproduce the study from the full environment in Ubuntu.

```bash
source .venv/bin/activate
export OPENBLAS_NUM_THREADS=1
python -m simulator.run
python -m simulator.validation
python -m scripts.paired
python -m scripts.benchmark
python -m scripts.search_benchmark
python -m scripts.report
```

The pilot requires a trusted catalog with known lengths and hashes. Live predictive prefetch stays off. No physical-device or field result, verified public deployment, broad HTTPS compatibility or novelty claim is implied. [Security assumptions](SECURITY.md) · [Remaining work](ROADMAP.md).

## Run the Day 1 demonstration

The [introductory lesson](docs/tutorials/day-01.md) still applies after setup. In `engine/` run `cmake --preset debug`, `cmake --build --preset debug`, then `./build/debug/sethu-engine --version` and `ctest --preset debug -V`. The current version is 0.3.0.

[Engineering article](docs/engineering-blog.md) · [Learning guide](docs/learning-journal/README.md) · [Portfolio materials](docs/portfolio.md) · [Contributing](CONTRIBUTING.md) · [Handoff](SESSION_HANDOFF.md)

Ownership and licensing await discussion. No distribution license has been selected. Review private details in the original brief before any public release.
