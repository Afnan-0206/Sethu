# Day 01 • A verifiable C++ foundation

**2026-12-14** · Engineering checkpoint passed. Student assessment pending.

## Plan

- **Objective and deliverable** — explain the edge problem, choose a development environment and produce a reproducible executable with an automated failure check.
- **Prerequisites** — basic C++ control flow, command-line access, Git, Ubuntu WSL2, a C++20 compiler, CMake, Ninja and Python. See [inventory](../architecture/environment.md).
- **Time budget** — 7 hours planned, including 75 minutes theory, 30 architecture, 150 guided work, 45 independent practice, 60 testing, 30 documentation and 30 interview preparation. This is an estimate, not elapsed time.
- **Files** — repository guides and handoff, original specification, architecture and decision notes, prior art, lesson, journal, Git rules, engine/CMakeLists.txt, engine/CMakePresets.json, engine/src/main.cpp and engine/tests/cli_contract.py.
- **Definition of completion** — verify local tools, preserve the brief, document prior work and assumptions, choose the worker boundary, build and execute the version command, test correct and incorrect calls, and leave a reproducible lesson and assessment.

## Work and evidence

Initialized a local Git repository on main. Preserved the original brief and prepared the [research comparison and interview guide](../research/prior-art.md). Chose WSL2 Ubuntu and designed a supervised C++ worker. Implemented only the CLI. [Day 1 lesson](../tutorials/day-01.md) covers edge and client–server roles, offline failure boundaries, HTTP, C++ compilation and linking, CMake, Ninja, RAII and testing. Student understanding remains to be demonstrated.

From the repository root in Ubuntu Bash, these commands reproduce the Debug check.

```bash
cd engine
cmake --preset debug
cmake --build --preset debug
./build/debug/sethu-engine --version
ctest --preset debug -V
```

Observed stdout from the executable was `sethu-engine 0.1.0`. Repeated configure, build and CTest with the release and sanitize presets.

| Final run | CTest suites | CLI cases | CTest wall time |
| --- | ---: | ---: | ---: |
| Debug | 1/1 | 5/5 | 0.42 s |
| Release | 1/1 | 5/5 | 0.46 s |
| Debug with ASan and UBSan | 1/1 | 5/5 | 0.49 s |

The same five cases ran in each build. Help and version returned 0. Missing, unknown and extra arguments returned 2 with usage on stderr. No sanitizer diagnostic was observed. Providing `wrong-version` as the test expectation deliberately failed only the version case. Restoring the normal CTest invocation passed. An unchanged incremental build also reported no work. These timings include test startup and process launches. They do not measure future download performance.

## Limitations and next work

No known CLI defect from the exercised cases. Initial sandbox inventory missed user tools and denied WSL queries. Host checks resolved the discrepancy. Ubuntu's curl runtime exists but the development files are missing. A package simulation proposed 31 installs and 13 upgrades. Nothing was installed. Recheck the plan before changes. No network listener, real download, user feedback, performance benchmark or LAN deployment exists.

## Assessment

Answer in your own words before using the lesson as a reference.

1. If a phone can open yesterday's worksheet but cannot request a new file from the origin, which network paths and services might still be working?
2. In the lesson's two-file scenario, why does a verified 2 MB prefix change the best order? What if the server ignores Range?
3. What tasks do CMake, Ninja, the compiler and the linker each perform? What can a missing shared library break after a successful build?
4. Why can RAII close a file on an early return yet leave a recovery problem after a process is killed?
5. Why test stdout, stderr and exit code independently? Name one defect today's tests cannot detect.

### Independent C++ exercise • 45–60 minutes

Implement a pure C++20 function `std::optional<std::uint64_t> chunk_count(std::uint64_t bytes, std::uint64_t chunk_size)` in a separate practice file. Count the chunks needed for a transfer, including a final short chunk. A zero chunk size is invalid even for an empty file. Use integer arithmetic, constant time, constant extra space and no heap allocation. Explain why your calculation cannot overflow. Write runnable tests before integrating anything into the CLI.

| Bytes | Chunk size | Expected |
| ---: | ---: | ---: |
| 0 | 4 | 0 |
| 8 | 4 | 2 |
| 9 | 4 | 3 |
| 1 | 0 | No value |
| 0 | 0 | No value |
| UINT64_MAX | 2 | 9223372036854775808 |
| UINT64_MAX | 1 | UINT64_MAX |

Bring the code, test output and overflow argument for review. No student submission has been evaluated.

**Suggested commit** — `feat(engine): bootstrap the C++20 CLI and verify its command contract`

**Day 2 objective** — review the exercise, check the libcurl development package, understand handle lifetimes, and fetch a known file from a controlled Python loopback server. Compare exact bytes and exercise a failed response without publishing a bad file.
