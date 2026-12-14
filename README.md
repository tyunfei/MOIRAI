# MOIRAI — The Threads of Survival

![MOIRAI project identity: The Threads of Survival](docs/media/moirai-banner.svg)

[![Host verification](https://github.com/tyunfei/MOIRAI/actions/workflows/ci.yml/badge.svg)](https://github.com/tyunfei/MOIRAI/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-667c63.svg)](LICENSE)
![Target: QNX 8.0](https://img.shields.io/badge/Target-QNX%208.0-667c63.svg)
![Language: C++17](https://img.shields.io/badge/Language-C%2B%2B17-667c63.svg)

**The future must survive the failure.**

[Quick start](#quick-start-native-qnx-on-windows-tested-configuration) · [Architecture](#architecture-and-qnx-specific-implementation) · [Research findings](docs/RESULTS.md) · [Codelab](docs/CODELAB.md) · [Native evidence](evidence/README.md)

A QNX 8.0-native research prototype for recovery-aware admission control and distributed, timed contingency execution in a simulated semiconductor robotic processing cell. A software crash does not undo physical work. MOIRAI asks whether the obligations created by admitting a job can still be recovered if the coordinator disappears.

**Category:** Robotics & Medical (industrial robotics) · **Target:** QNX 8.0.0, x86-64 QEMU · **Toolchain:** QNX SDP 8.0 `q++ -Vgcc_ntox86_64`, C++17 · **UI:** v3.12, Windows/Linux host · **License:** MIT

## Why recoverability matters

A supervisory controller can be restarted, but a wafer already committed to a physical operation cannot be rewound. Time continues to pass; the transfer robot and compatible recovery destinations remain finite resources. MOIRAI asks a different question from ordinary scheduling: **can the system still recover the obligations it creates if its coordinator disappears?**

MOIRAI models a small semiconductor-inspired robotic cell to investigate this question. It admits recoverable work, compiles a contingency policy, and checks whether distributed execution actually satisfies that policy after a deliberate coordinator failure.

## What makes it different

- **CLOTHO — Admission:** distinguish mandatory in-flight work from optional new work; reject infeasible obligations and defer optional jobs when recovery capacity is insufficient.
- **LACHESIS — Policy compilation:** exact bounded search over job order, buffer assignment and admitted subsets; robust admission across enumerated, observable fault profiles.
- **ANANKE — Verification:** independent policy verifier and Python trace checker; invalid or incomplete recovery is reported, not certified.
- **ATROPOS — Execution:** separate native agent processes, arming barrier, shared renewable lease, actual coordinator SIGKILL, prerequisite-gated recovery.
- **CHRONOS — Timing:** QNX private channels, monotonic timer pulses, observed execution lateness and scheduling comparison.

The local dashboard renders a simulated cell and replays measured process events received from QNX over SSH. It is not a live hardware telemetry stream. No external AI API, account, Node dependency or network asset download is required at runtime.

## At a glance

<table>
<tr>
<td width="62%" valign="top">
<h3>From mathematical policy to native recovery</h3>
<p>Compile the recoverable workload, verify its constraints, then terminate the coordinator and observe the independent recovery agents execute their preloaded policies.</p>
<p><strong>3,000</strong> seeded benchmark cases · <strong>+24.62%</strong> aggregate modeled utility · <strong>0</strong> reported planner invariant failures.</p>
<p><a href="docs/RESULTS.md">Explore the measured results</a> · <a href="docs/CODELAB.md">Follow the hands-on codelab</a></p>
</td>
<td width="38%" align="center"><img src="docs/media/portal-artwork.webp" alt="Original MOIRAI armillary sphere artwork from the v3.12 Discover interface" width="300"/><br/><sub>Original v3.12 interface artwork — not a screenshot or measured data.</sub></td>
</tr>
</table>

| Plan | Execute | Verify | Explore |
|---|---|---|---|
| Exact constrained search and robust common-set admission | Independent QNX agents triggered by renewable lease expiry | Separate model and runtime trace checks | Interactive 3D Mission Control and four research tools |

The main demonstration uses two simulated wafers. With Balanced production, both can be admitted (modeled utility 160). Under the Deadline conflict preset, only mandatory Wafer A is admitted (utility 90). Robust admission retains the common feasible set across enumerated disturbances. A blocked mandatory obligation is explicitly diagnosed rather than silently discarded.

## Native QNX evidence

| Experiment | Observed result |
|---|---:|
| Latest native validation | 18/20 checks (all 17 non-stress checks passed; 1/3 stress runs passed) |
| Earlier native validation | 19/20 checks |
| Synthetic exact-vs-greedy benchmark | 3,000 cases, 0 reported invariant failures |
| Aggregate modeled utility | 273,749 vs 219,674 (+24.62%) |
| Cases improved | 986 |
| Native planning latency (latest run) | median 5.071 µs; p99 28.178 µs |
| Survivability Atlas | 63 model scenarios |
| Scheduling comparison | 7/10 successful equal-priority; 7/10 isolated (one isolated startup failure without trace) |

**Limitations:** CPU stress produces intermittent readiness, transfer-completion and heartbeat startup timeouts. Priority isolation was implemented and verified on QNX but did not demonstrate improved pass rate in this small experiment. All failures are retained. Utility is a synthetic weight, not actual yield, cost savings or production throughput. QEMU timing is empirical, not a certified bound. No physical machinery is connected.

[Full experimental results and methodology](docs/RESULTS.md) · [Latest target identity](evidence/qnx-final/20261213T193207673319Z/target.json) · [Latest native report](evidence/qnx-final/20261213T193207673319Z/report.json) · [Successful native trace](evidence/qnx-final/20261213T193207673319Z/normal-1.jsonl) · [Failed stress response](evidence/qnx-final/20261213T193207673319Z/stress-2.json) · [Benchmark](evidence/qnx-final/20261213T193207673319Z/benchmark.json) · [Scheduling comparison](evidence/qnx-scheduling/20261213T192737432184Z/report.json)

## Quick start: native QNX on Windows (tested configuration)

Clone the public repository (or download its ZIP from GitHub):

```cmd
git clone https://github.com/tyunfei/MOIRAI.git
cd MOIRAI
```


Install your own licensed QNX SDP 8.0, x86-64 QEMU target image and QEMU; Python 3.10+, Windows OpenSSH Client and a modern browser. Configure the VM SSH forward and key as explained in [QNX setup](docs/QNX.md). The tested checkout was `C:\moirai`; scripts resolve the repository relative to their own location and default to the SDK at `C:\qnx800`, loopback port 2222, user `qnxuser` and an external key in `C:\QNXWorkspace`. Adapt installation paths as needed. Never include SDK images, licenses or private keys in this repository.

From Windows Command Prompt in the repository, with QEMU running (if stopped, launch `scripts\start-qnx.cmd` in a separate window first):

```cmd
scripts\build-deploy.cmd
scripts\start-dashboard.cmd
```

Open http://127.0.0.1:8765, click the sphere and confirm QNX CONNECTED. Select Balanced production, compile, then execute coordinator termination and recovery. Keep the dashboard terminal and QEMU running. In another CMD:

```cmd
py -3 tools\final_validation.py
```

The suite records every outcome. For the scheduling comparison, stop the dashboard and avoid concurrent experiments:

```cmd
py -3 tools\compare_scheduling.py --repeats 10
```

See [QNX setup](docs/QNX.md) for manual target commands and [codelab](docs/CODELAB.md) for a guided exercise.

## Portable host development (Linux / WSL)

```sh
make
make test
python3 tools/serve.py
```

This runs independent POSIX processes and labels their traces `posix-host`. It is useful for development, but **not native QNX evidence**. The server is loopback-only. Use Python 3.10+, a C++17 compiler, GNU make and a browser. Optional `node --check web/app.js` checks syntax only.

```sh
build/moirai plan scenarios/balanced.txt /tmp/balanced.policy
build/moirai verify scenarios/balanced.txt /tmp/balanced.policy
build/moirai run scenarios/balanced.txt /tmp/balanced.policy 100
build/moirai robust scenarios/balanced.txt scenarios/delayed.txt scenarios/buffer_loss.txt
build/moirai benchmark 3000 42
```

## Architecture and QNX-specific implementation

```mermaid
flowchart TD
    A[Physical-obligation ledger] --> B[Exact and robust planner]
    B --> C[Independent policy verifier]
    C --> D[Preloaded local policies and arming]
    D --> E[Coordinator renews shared lease]
    E --> F[Coordinator SIGKILL and lease expiry]
    F --> G[Independent feeder, chamber, transfer and buffer processes]
    G --> H[Measured native trace and runtime checks]
    H --> I[Independent Python trace checker]
    I --> J[Host dashboard replay]
```

| File | Purpose |
|---|---|
| `src/planner.cpp`, `src/robust.cpp` | Exact constrained search and common admitted set across profiles |
| `src/verifier.cpp` | Independent model feasibility checks |
| `src/runtime.cpp` | Native `ChannelCreate`, `ConnectAttach`, `SIGEV_PULSE_INIT`, `timer_create`, `timer_settime`, `MsgReceivePulse`, and `pthread_setschedparam`; POSIX shared memory, fork and coordinator termination |
| `src/benchmark.cpp` | Seeded synthetic comparison |
| `tools/qnx_bridge.py`, `tools/serve.py` | Host SSH/API bridge to native executable |
| `tools/verify_trace.py` | Independent structural and timing verification; not cryptographic provenance |
| `web/` | Local interactive digital twin; Three.js r160 bundled with MIT notice |
| `tests/` | Automated host regressions including independent exhaustive oracle |
| `evidence/` | Retained native and host results, explicitly separated |

The solver supports up to six jobs and six slots. Robust policies require the profile to be observable before arming; arbitrary failures after arming are outside the verified contract. See [engineering design](docs/ENGINEERING.md), [results](docs/RESULTS.md), [third-party notices](docs/THIRD_PARTY_LICENSES.txt) and [asset provenance](docs/ASSETS.md).

## Documentation and judge's guide

| Start here | What to find |
|---|---|
| [Getting started](START_HERE.md) | Choose the native or portable host route |
| [QNX setup](docs/QNX.md) | SDK, QEMU, trusted SSH, build and native CLI commands |
| [Engineering design](docs/ENGINEERING.md) | Model, search, robust recourse and runtime architecture |
| [Experimental results](docs/RESULTS.md) | Benchmark, atlas, validation and scheduling comparison |
| [Codelab](docs/CODELAB.md) | Guided exercises and independent verification |
| [Evidence index](evidence/README.md) | Original and final native reports, JSONL traces and certificates |
| [Third-party material](docs/ASSETS.md) | License notices and artwork provenance |
| [Competition submission notes](docs/SUBMISSION.md) | Category, QNX connection and release context |

### Quick evidence walkthrough (no QNX installation required)

1. Inspect the [target identity](evidence/qnx-final/20261213T193207673319Z/target.json) to confirm QNX 8.0.0 x86-64.
2. Inspect the [successful native run](evidence/qnx-final/20261213T193207673319Z/normal-1.jsonl): locate `COORDINATOR_KILLED`, both `BUFFER_CAPTURE` events and the final `valid:true` summary. Compare coordinator and agent PIDs.
3. Compare the [nominal plan](evidence/qnx-final/20261213T193207673319Z/plan-balanced.json) with the [deadline-conflict plan](evidence/qnx-final/20261213T193207673319Z/plan-default.json) and the [robust buffer-loss execution](evidence/qnx-final/20261213T193207673319Z/robust-buffer-loss-run.jsonl).
4. Read the [seeded benchmark](evidence/qnx-final/20261213T193207673319Z/benchmark.json) and [research results](docs/RESULTS.md) for the measured improvement, test conditions and limitations.

For a quick inspection without installing the SDK, read the [successful native recovery trace](evidence/qnx-final/20261213T193207673319Z/normal-1.jsonl) and [corresponding certificate](evidence/qnx-final/20261213T193207673319Z/normal-1-certificate.json). With Python installed, run:

```sh
python tools/verify_trace.py evidence/qnx-final/20261213T193207673319Z/normal-1-certificate.json
```

This checks retained evidence; it does not execute a new native run or authenticate the trace's origin.

## Reproducibility and responsible scope

The native source was cross-compiled on Windows and executed on QNX 8.0.0 x86-64 QEMU. Evidence is provided as retained JSON/JSONL logs, with host results identified separately. The repository does not include SDK binaries or a QNX image. The exact compiler revision and original executable checksum were not captured with every historical trial. Trace validation does not authenticate provenance. This is an experimental software model, not a production controller, safety interlock or safety-certified device. Do not connect it to real industrial equipment.

MIT license applies to original project code and documentation; third-party notices are retained. See [LICENSE](LICENSE).
