# SETHU • project context

[Original brief, all 26 sections](docs/initial-specification.md) · [Progress](ROADMAP.md) · [Session handoff](SESSION_HANDOFF.md)

## Mission

Can one ordinary laptop help more students get useful material by their individual deadlines when the internet cuts out, storage is scarce and demand changes? Build for a school, library or hostel with an authorized local network. Preserve access to completed, approved material while the internet is down. Test the assumptions with people before treating them as requirements validated in the field.

The accelerated pilot is now implemented locally. [Runtime and ownership](docs/architecture/runtime.md) supersede Day 1 design proposals. The single Python coordinator launches bounded, short-lived C++ children. The release candidate favors benefit per remaining byte based on the [synthetic comparison](docs/experiments/results.md).

The learning objective is for a second-year CS student familiar with C++, Python, algorithms, OS, networks and databases to build, explain and defend the system independently. Portfolio claims must follow evidence. SETHU is a working name. Check conflicts and discuss ownership and redistribution before licensing or public release. Review the personal context in the original brief before sharing.

## Limits and choices

- 30 development days, roughly 6–8 hours each, 180–240 hours in total. Track real progress separately from calendar dates. Keep core transfer correctness, offline serving and comparative experiments ahead of model count and interface breadth.
- ₹0 software budget. Everything essential must run locally. Prefer open source, CPU models, bounded queues, explicit disk and network budgets. No paid APIs or required cloud, GPU or container service.
- HP ProBook x360 435 G8, Ryzen 7 PRO 5850U, nominal 16 GB RAM, integrated graphics, Windows x64. [Day 1 measurements and environment](docs/architecture/environment.md).
- Use Ubuntu on WSL2 for engineering. Plan one locally deployed application with a Python coordinator, SQLite, a child C++20 transfer worker and a browser client. [System boundaries](docs/architecture/overview.md) and [worker decision](docs/decisions/0001-worker.md).
- Defaults are loopback only, approved resources only, private local state, prefetch off. Treat connectivity as uncertain. The upstream and local network can fail independently.

## Research objective

Version 0.3.0 adds [interactive comparisons](docs/decisions/0003-lab.md). The new [held-out synthetic evaluation](docs/experiments/v2.md) improves mean on-time arrivals with Adaptive V2 but increases long waits. Keep V2 optional. Preserve seeds 101–125 as historical evidence. Use new workloads to assess future changes.

Test whether scheduling shared, partially downloaded resources using request deadlines and observed connectivity can improve on-time access without hiding starvation, retries or storage costs. [Prior work and proposed experiment](docs/research/prior-art.md) define the starting point. Keep synthetic, controlled local and field evidence separate. Synthetic and loopback results are available. Field utility and originality remain unproven.
