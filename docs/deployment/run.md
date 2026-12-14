# Local operation

## Already built on the project laptop

From PowerShell in the repository use `./Start-Sethu.ps1`, or enter `wsl.exe -d Ubuntu -- bash scripts/demo.sh`. Visit [the local library](http://127.0.0.1:8787/). If the existing session is running, open it directly. Stop your own foreground session with Ctrl+C. One process may own a library at a time.

The demo has nine original generated study resources. On first start three are local. The other six come from a real HTTP fixture on a random loopback port. The fixture and worker both run locally. Existing successful downloads persist under `var/demo`. The count will change as you test. No external assets are needed at runtime.

1. Search for **round robin**. Open the CPU scheduling notes and check the first page. The Related toggle tries an optional CPU latent index on the local collection. Its first use can be slow. Clear the toggle for regular FTS.
2. Request an uncached item and set a deadline. Observe Download queue and Community requests. Open the same URL in a separate browser profile and request that item while downloading. Check the two waiting requests and one active worker for that version.
3. Choose **Operator sign in**. The local server writes a fresh credential to `var/demo/admin.token` on startup. Use it only in the local browser. Lock controls afterward. Access to the host account and directory is trusted.
4. While a large fixture is active, pause it. Switch off the test origin in Settings, open a ready file, resume and watch retries. Restore the origin. Resume manually if the bounded retry limit has expired. This switch affects new origin requests. The controlled worker-kill test exercises midstream loss.
5. Compare captured bytes and application counters in Network and Analytics. The Experiments tab shows synthetic summaries only after the simulator has run. It does not retrain a model from browsing data.

## Clean setup

Prerequisites are Linux x86-64 with a C++20 compiler, CMake ≥3.21, Ninja, OpenSSL development headers, libcurl ≥7.85 development headers or a matching Ubuntu libcurl4t64 runtime package, Python with venv, pip supporting --python, SQLite FTS5, and Node.js 22.22+ with npm. Tested on Ubuntu 26.04 WSL2 with Python 3.14.4 and the Windows Node 24.14.1 installation. Initial dependencies need internet access or populated caches. Confirm setting up new machines with the operator.

In Ubuntu from the project root run

```bash
bash scripts/setup.sh
bash scripts/check.sh
```

Use `bash scripts/setup.sh --core` for the smaller API and worker environment. It skips NumPy, SciPy, scikit-learn and Ruff. Run `.venv/bin/python -m pytest backend/tests` instead of the full research checks. The setup script extracts headers into ignored storage when possible. If the exact package version is unavailable, use a compatible distribution installation of libcurl4-openssl-dev. CMake links the shared runtime. No global installer is invoked by this script.

From the repository root, build the frontend using one OS for both npm steps. The Windows host is the tested choice for this checkout. Do not mix native Node modules across Windows and Ubuntu.

```powershell
npm ci --prefix frontend
npm run build --prefix frontend
```

Use a fresh frontend directory for `npm ci` or expect it to replace the existing dependency tree. Restart the server after the first browser bundle is built. Chrome is needed only for the headless test, `npm test --prefix frontend`, against the running demo. The optional environment variable `SETHU_TEST_TRANSFER=1` drives two isolated browser sessions, checks distinct receipts, a single upstream payload and a local digest, then opens the guide. Use an idle demo with at least one uncached resource and its test origin enabled. This check adds two requests to the demo and caches one additional item.

## Reader and host controls

Select a bookmark on a resource to add it to **Saved** on this browser. Bookmarks use local storage and have no effect on shared eviction. **My requests** stores the latest receipt per title in session storage for up to 50 different resources. Select a title to see the server's receipt and original deadline. **Clear tab history** forgets those receipts without cancelling anyone's job. Browser session restoration and duplicated tabs can retain this storage. On shared devices clear the history and any saved bookmarks before handing over the browser.

In **Download queue**, numbered jobs are the current eligible backlog. The order can change as new requests arrive. On the host, [Experiments](http://127.0.0.1:8787/#lab) accepts synthetic workloads. Saved studies appear after their respective runners have completed. On a private network readers can view existing summaries. Simulation and operator controls require a host-only session.

## Separate real library

Stop the process owning the target directory before catalog operations. In Ubuntu, for a file you own, adapt the path and attribution.

```bash
source .venv/bin/activate
python -m backend import ./my-notes.pdf --title "My notes" --category Class --mime application/pdf --credit "Author, permission and license"
python -m backend serve
```

To approve an HTTP(S) source, use `python -m backend approve --help`. Provide a direct vetted URL with no embedded credentials, its byte length and a separately trusted lowercase SHA-256. Redirects are rejected. Keep the source and catalog operator-controlled. For a changed version approve its new identity. Text, PDF, MP4, MP3 and opaque binary content are supported. The MIME value is an operator declaration. Verify the content before approval.

The normal library uses `var/library`. The CLI also accepts `--data DIRECTORY` before the subcommand for a dedicated private, empty directory. Never point it at a personal file collection. Back up all state with the server stopped. Keep storage private with the host filesystem permissions. Rotated tokens in the backup must be protected. A running process and the user account need exclusive control of managed paths.

## Private network pilot

Follow the [pilot checklist](pilot.md) and record the route, content rights and second-device results.

Default binding is loopback. With explicit authorization on a trusted, isolated private LAN, use `python -m backend serve --lan-address PRIVATE_INTERFACE_IPV4` and the selected port. Operator HTTP controls are disabled in this mode. Plain HTTP shares library content with reachable peers. Never forward the service to the public internet. Do not use a public or shared guest network.

Under WSL NAT, a phone cannot generally use the guest's address or the Windows loopback URL. Review [the phone test plan](../architecture/environment.md) with the network owner before choosing a narrow interface-specific forwarding rule or mirrored networking. No firewall or network changes were made here. Verify on a physical phone, record the actual route and remove any temporary access after the session. Browser installation, service workers, TLS termination and a native Windows engine are outside this pilot.
