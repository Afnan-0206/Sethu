# Contributing

Read [working rules](AGENTS.md), the [handoff](SESSION_HANDOFF.md) and [deployment guide](docs/deployment/run.md). Keep changes focused. Add a controlled regression case and explain the invariant, failure mode and cost. Use C++20 with RAII, typed Python at boundaries and strict TypeScript. Keep catalog paths operator-owned and runtime data outside Git.

Run `bash scripts/check.sh` in the full Ubuntu environment. Build the browser with `npm run build --prefix frontend`. Test against the isolated demo with `npm test --prefix frontend`. For research changes regenerate identical workloads, retain raw data privately and report both gains and regressions. Review diffs, licenses, ignored files and any credential exposure before proposing a commit. No external submission or distribution until ownership and licensing have been agreed.
