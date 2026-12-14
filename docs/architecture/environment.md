# Development environment

Read-only inventory on 2026-12-14. The restricted shell initially hid user Python installations and denied WSL, Docker and CIM queries. Host checks resolved those differences. The repository began empty. No tools were installed or reconfigured.

| Check | Windows host | Ubuntu under WSL2 |
| --- | --- | --- |
| OS | Windows 11 Pro x64 build 26300, PowerShell 7.7.0 | WSL 2.6.3.0, Ubuntu 26.04 LTS x86-64, kernel 6.6.87.2 |
| Capacity | Ryzen 7 PRO 5850U, 8 cores / 16 logical processors, 15.31 GiB visible RAM, 3.58 GiB free at check, 175.8 GiB free on C | 7.4 GiB memory visible, 5.6 GiB available at check, 2 GiB swap |
| Git | 2.53.0.windows.2 | 2.53.0 |
| C++ | No host compiler, CMake or Ninja found on PATH. Android SDK has its own CMake and NDK | GCC/G++ 15.2.0, CMake/CTest 4.2.3, Ninja 1.13.2, Make 4.4.1 |
| Python | Default 3.12.10 | 3.14.4, venv, pip 25.1.1, pytest 9.0.2, SQLite 3.46.1 via stdlib |
| Node / npm | 24.14.1 / 11.11.0 | 22.22.1 / 9.2.0 |
| Other | Docker client and Desktop Linux engine 29.7.2, curl 8.23.0, Android platform-tools sqlite3 3.50.6 | curl/libcurl runtime 8.18.0, OpenSSL development files 3.5.5, GoogleTest 1.17.0 |

Memory snapshots are time-dependent. Host and VM figures overlap. WSL virtual disk capacity does not increase physical free space. Use two concurrent build jobs initially. No idle or load benchmark has run.

## Primary environment

Use Ubuntu for the compiler, tests and eventually backend. Windows is useful for editing, browser testing and a possible native LAN host. Native Windows would avoid WSL NAT but would need a verified desktop C++ toolchain and matching libraries. Android tools do not establish that capability. Linux already has the build stack and is appropriate for deployment rehearsal.

Keep this workspace on the Windows drive for continuity. Build from the Ubuntu shell in the same directory. Avoid mixing Windows and Linux build trees or virtual environments. If file-heavy work becomes slow, measure with a separate build directory on the Linux filesystem first. See [Microsoft on filesystem interop](https://learn.microsoft.com/en-us/windows/dev-environment/wsl-interop).

## Dependencies deferred

- Day 2 needs the C/C++ libcurl headers and linker files. Ubuntu has the runtime, but no development package or standard curl header was found. Recheck `apt-cache policy libcurl4-openssl-dev` and review proposed changes with `apt-get -s install libcurl4-openssl-dev` before installing. Verify via CMake and a controlled loopback test. A functioning curl executable alone cannot compile a libcurl application.
- Clang, clang-format, pkg-config, Catch2 and SQLite C development headers were absent in the checks. GCC, CMake and Python's sqlite3 suffice for the current design. Add tools only for a specific need. GoogleTest is available for C++ unit tests.
- No FastAPI, Pydantic, Uvicorn, SQLAlchemy or ML stack appeared in the Ubuntu system pip inventory. Check compatibility in a project venv before those milestones. No frontend package, container or ML model is needed today.

## Physical phone test, planned for Day 14

The observed WSL mode is NAT. A Windows browser reaching localhost does not establish phone reachability. See [Microsoft's WSL networking guide](https://learn.microsoft.com/en-us/windows/wsl/networking).

1. First test on Ubuntu loopback and then from the host. Confirm a preloaded local resource, the health response and the expected digest. Keep the admin interface on loopback.
2. With permission on a private test Wi-Fi network, check peer isolation. Choose one explicit LAN route. Under NAT use a temporary Windows forward bound only to the chosen private interface and port targeting the guest service address, with narrowly scoped firewall access. Recheck the guest address after restarts. Alternatively evaluate mirrored mode with its firewall or native Windows hosting. Avoid public or router forwarding.
3. Connect the phone to that SSID, disable cellular fallback and browse to the laptop's private Wi-Fi address and test port. Record actual content bytes or digest and distinct client results. Stop only the controlled upstream fixture. Verify fresh LAN requests still read existing resources and pending items remain pending. Restore the fixture and check recovery.
4. Remove temporary access, return to loopback and verify external access is closed. Record failures separately for application, routing and Wi-Fi isolation. No LAN exposure or phone test occurred on Day 1.
