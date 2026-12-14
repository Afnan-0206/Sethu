# Day 1 • From a student's request to a tested executable

**Objective** — trace a resource request through the proposed application, then explain every step between C++ source and an observable command. No transfer code is needed today.

## 1. A small example where ordering matters

Imagine a teacher has approved two files. The internet can deliver 1 megabit per second for 120 seconds before an outage. The laptop and local Wi-Fi stay up. Ignore protocol overhead for this exercise. Use decimal MB and Mbps.

| File | Remaining data | Waiting students | Needed within |
| --- | ---: | ---: | ---: |
| Video | 12 MB | 8 | 120 s |
| Worksheet | 4 MB | 5 | 40 s |

Capacity is 1 × 120 / 8 = 15 MB. Fetching both needs 16 MB. A video-first scheduler needs 96 seconds for the video and another 32 for the worksheet. Eight students have on-time availability. Worksheet-first finishes it in 32 seconds but leaves only 88 seconds for the video, so five have on-time availability. Earliest deadline and maximum beneficiaries can disagree. If the video were already 2 MB complete and safely resumable, worksheet-first would finish both in 112 seconds.

This is a worked arithmetic example. It assumes distinct students, known sizes and no LAN delay. It is not evidence about a deployment. Ask what changes if all five worksheet users also requested the video. Counting requests and counting unique users can give different conclusions.

## 2. Three boundaries that matter

**Edge computing** places work near the people using it. Here a laptop on the school network stores verified copies and chooses what to download. Fifty independent 100 MB transfers would cost 5,000 MB upstream. One perfect shared transfer costs 100 MB, a hypothetical reduction of 1 − 100 / 5,000 = 98%. Fifty full local reads can still move 5,000 MB across Wi-Fi. Include retry and unused bytes in real measurements.

**Offline-first design** makes the local library usable without a live origin, remote login, external fonts or cloud database. Separate upstream reachability, laptop health and phone-to-laptop reachability. If only the internet fails, a ready worksheet should open and a missing one should remain pending. If the laptop fails too, a phone needs its own copy for continued access.

**Client–server design** assigns roles per connection. The phone asks the edge application for a resource. The laptop serves it and acts as an HTTP client when fetching the underlying file. The browser never needs a path into the laptop's filesystem. Multiple local requests can share one upstream job and retain different deadlines.

## 3. What an HTTP download actually promises

A client sends a GET request for a resource. The response includes a status, headers and possibly a body. Read it in bounded buffers. A successful socket connection says nothing about whether the response is the requested file. For example, a missing file can return a 404 with an HTML body.

Suppose the first 1,024 bytes are already on disk. The next byte has offset 1,024 because indexing starts at zero. A future client could request `Range: bytes=1024-` with a suitable strong validator in `If-Range`. Check that a 206 response begins at the expected offset, names the right representation and has consistent lengths. If a 200 response contains the complete file, appending it would repeat the prefix. Restart safely. A 416 alone does not prove completion. See [HTTP Semantics, range requests](https://www.rfc-editor.org/rfc/rfc9110.html#section-14) and [If-Range](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.5).

Use a maintained HTTP library to handle protocol details and TLS. The application remains responsible for status handling, retry budgets, file ownership and validation. A matching locally recomputed hash can detect changes since the hash was recorded. To verify against the publisher's intended file, compare with a trusted expected hash.

## 4. Read today's implementation

Open [main.cpp](../../engine/src/main.cpp). Predict the following before running the commands.

```text
if exactly one user option exists
    if it is --version, print build version and return success
    if it is --help, print usage and return success
write usage to the error stream and return 2
```

- `argc` includes the executable name in normal shell invocations. Check the count before accessing `argv[1]`. Ignoring extra arguments could mask a caller error.
- `std::string_view` borrows the argument's characters. Its backing storage survives this comparison. A view into a destroyed temporary string would be unsafe.
- `std::cout` carries requested output. `std::cerr` carries diagnostics. A script checks the exit code without parsing English. This small convention is the beginning of an interface between programs.
- Constructing a view from a null-terminated argument scans for the end. For an option of length n, this path takes O(n) time and O(1) extra program storage, excluding standard stream internals.

## 5. CMake, Ninja, compiler and linker

Run the [build instructions](../../README.md#run-the-day-1-demonstration). Each stage has a separate job.

1. **Configure and generate.** CMake reads [the project](../../engine/CMakeLists.txt) and [preset](../../engine/CMakePresets.json), detects the compiler and Python, and writes a Ninja build graph. The target requests C++20 without compiler-specific language extensions. The project version supplies `SETHU_VERSION`.
2. **Build.** Ninja identifies stale outputs from their dependencies. The compiler preprocesses includes and macros, checks C++ types, generates machine instructions and assembles an object file. An object can still reference symbols provided elsewhere.
3. **Link.** The linker combines objects and resolves references against libraries to make the executable. Static linking incorporates needed object code from archives. Dynamic linking leaves shared libraries for the runtime loader to resolve. Static builds can ease some deployment problems at the cost of duplication and rebuilding for updates. Dynamic builds depend on compatible installed libraries. Both can coexist in one binary.
4. **Observe.** In Ubuntu, run `ldd ./build/debug/sethu-engine` on your own build. The verified build listed `libstdc++.so.6` and `libc.so.6`. Run `cmake --build --preset debug --verbose` again. With no inputs changed, Ninja can skip work.
5. **Test.** CTest launches the registered suite against the executable selected by CMake. A successful compile alone cannot check exit codes or prevent misleading output.

## 6. Resource lifetime and language choice

RAII means Resource Acquisition Is Initialization. Associate a resource with an object whose lifetime governs cleanup. For example, this illustrative function accepts a trusted local path.

```cpp
#include <filesystem>
#include <fstream>

bool has_first_byte(const std::filesystem::path& file) {
    std::ifstream input{file, std::ios::binary};
    if (!input) {
        return false;
    }
    return input.peek() != std::ifstream::traits_type::eof();
}
```

The stream owns the open file. Its destructor runs when the scope ends on an ordinary return or exception unwinding. This teaching example deliberately groups empty and unreadable files into one false result. A transfer engine must distinguish errors and check write and close outcomes. Destructors alone cannot recover from abrupt process termination. Durable state and restart checks solve a separate problem.

C++ gives direct control over buffer sizes, file lifetimes, library handles and concurrency. It also exposes lifetime and synchronization mistakes. Python can already handle network I/O well, especially when the internet is the bottleneck. The reason to explore C++ is explicit resource control and systems learning. Any speed or memory advantage must be measured. Keep orchestration, policy evaluation and experiments in Python.

## 7. What a test proves

A unit test calls a small piece of logic in isolation, such as a future function that calculates a byte range. Today's [five checks](../../engine/tests/cli_contract.py) are process-level contract tests using Python's standard-library unittest runner. They launch the real executable and compare exact stdout, stderr and exit code. They cover help, version, missing, unknown and extra arguments. This catches integration mistakes such as a missing version definition.

Try `./build/debug/sethu-engine --download` followed immediately by `echo $?` in Bash. Expect usage and code 2. An intentionally wrong expectation is a useful negative control. From `engine/`, `python3 tests/cli_contract.py ./build/debug/sethu-engine wrong-version` should fail only the version case. Run `ctest --preset debug -V` again to restore the normal test context. Neither command modifies the source.

Continue with the [assessment](../learning-journal/day-01.md#assessment).
