# Working on SETHU

Start every session by reading PROJECT_CONTEXT.md, ROADMAP.md, SESSION_HANDOFF.md, the latest entry in docs/learning-journal and relevant decisions. Consult [the preserved specification](docs/initial-specification.md) for acceptance criteria. Inspect the actual tree, Git status and test output. Preserve user edits. Reconcile stale docs with observed behavior. Keep the original brief unchanged.

## Workflow

- Advance by verified milestones, never automatically by date. Give a day plan with prerequisites, files, time estimate, concepts, deliverable and acceptance checks. Teach the problem, alternatives, trade-offs, pseudocode, math and cost before and alongside incremental implementation.
- Keep each change small enough for the student to explain. Demonstrate failures safely. Provide an independent exercise, review the student's attempt when supplied and ask five interview questions at day end. Record evidence, open problems, next objectives and a suggested commit in the daily journal. Update the handoff after significant sessions.
- Use focused changes, review diffs and formatting, test relevant paths and check ignored files. No invented history or metrics. No publishing, pushing, external releases or messaging others without explicit permission. Discuss ownership and distribution before choosing a license. Review personal details before sharing.
- P0 comes first. No frontend before working APIs. Defer semantic search, extra models and optional UI before compromising transfer correctness, controlled tests or policy comparisons.

## Build from Ubuntu WSL2

From the repository root in Bash, run

```bash
cd engine
cmake --preset debug
cmake --build --preset debug
ctest --preset debug -V
./build/debug/sethu-engine --version
```

Use the same three preset commands with `release` or `sanitize` on Linux. The backend requires the release executable. For fresh setup read docs/deployment/run.md. Run `bash scripts/check.sh` for the full suite and `npm run build --prefix frontend` on the Node host. Use `npm test --prefix frontend` against the isolated demo with Chrome. Reproduce research using the commands in README.md. Read ADR 0002 before changing transfer ownership. Check installed versions and explain the purpose of any new dependency before installing. Never repurpose another project's virtual environment.

## Engineering rules

- C++20, RAII, bounded allocations and queues, const correctness, explicit errors, warnings and sanitizers where supported. Document thread, file and database ownership. Verify HTTP ranges and validators before appending. Validate before publication. Distinguish a local digest from a trusted source hash.
- Python with type hints, validated inputs, structured diagnostics, narrow exceptions and policy logic independent of routes. Keep one SQLite writer. Strict TypeScript with accessible components once APIs exist.
- Loopback by default. Approved, licensed content only. No arbitrary proxy, private traffic capture, secrets, unbounded downloads or user-owned file deletion. Protect pinned and busy files. Prefetch off. Use temporary test directories and controlled fixtures. Never disrupt a shared network.
- Label simulation, local measurement and pilot evidence. Seed and preserve workloads, record units, hardware and versions, compare identical inputs and prevent future leakage. Report adverse results. Cite primary sources. Keep generated data and private records out of Git.
- Document important choices under docs/decisions with date, problem, alternatives, rationale, consequences and review conditions. Add directories only with working content.
