# Experimental results — December 2026

## Setup and provenance

Observed target: `QNX qnxqemu 8.0.0 2026/06/05-16:26:03EDT x86pc x86_64`. Windows SDK 8.0 cross-compiler variant `gcc_ntox86_64`, QEMU TCG, two virtual CPUs, 4096 MB RAM (as configured in the checked-in helper). Native execution uses 100 ms model ticks for final validation and scheduling tests. Raw traces have PIDs, scheduled ticks, actual relative monotonic times and lateness. This is a simulated cell; no sensors or actual robot motion are measured. Original toolchain micro-version, binary hashes and host-load measurements are not available for every retained trial. Directory names use UTC, local execution occurred on 14 December Singapore time. Earlier evidence is deliberately retained, not relabeled as latest.

## 1. Native regression suite

| Test group | Original | Updated |
|---|---:|---:|
| Target | 1/1 | 1/1 |
| Planning (five scenarios) | 5/5 | 5/5 |
| Infeasible run refusal | 1/1 | 1/1 |
| Robust profiles | 4/4 | 4/4 |
| Normal runs | 3/3 | 3/3 |
| Stress runs | 2/3 | 1/3 |
| Robust buffer-loss run | 1/1 | 1/1 |
| Atlas and benchmark | 2/2 | 2/2 |
| Total | 19/20 | 18/20 |

Raw reports: [original](../evidence/qnx-final/20261213T190419119159Z/report.json), [updated](../evidence/qnx-final/20261213T193207673319Z/report.json). The original failure missed Wafer B buffer capture; [five additional native stress runs](../evidence/qnx-final/20261213T190419119159Z/stress-diagnostics.txt) succeeded, then the [extended experiment](../evidence/qnx-final/20261213T190419119159Z/stress-extended.txt) stopped on its first run at a prerequisite timeout (exit 5). The updated runtime reported Wafer A transfer-completion wait timing out at 825.331 ms vs 800 ms, and insufficient transfer margin for B ([stress-1](../evidence/qnx-final/20261213T193207673319Z/stress-1.json)). The second stress run returned a readiness prerequisite timeout at 715.439 ms vs 400 ms and a heartbeat startup timeout ([stress-2](../evidence/qnx-final/20261213T193207673319Z/stress-2.json)). It did not return a full trace. No additional failures were suppressed. A valid balanced [normal trace](../evidence/qnx-final/20261213T193207673319Z/normal-1.jsonl) demonstrates both simulated wafers captured after coordinator termination. The [robust buffer-loss run](../evidence/qnx-final/20261213T193207673319Z/robust-buffer-loss-run.jsonl) demonstrates a different verified policy under a known pre-activation profile.

## 2. Exact planner vs greedy

3,000 synthetic cases, seed 42. Both algorithms use the same model feasibility verifier. The greedy baseline is mandatory-first, earliest-deadline with first compatible available slot, not a state-of-the-art industrial scheduler. See `src/benchmark.cpp` for generation and `docs/ENGINEERING.md` for model assumptions.

| Metric | Latest native observation |
|---|---:|
| Exact feasible | 2,332 / 3,000 |
| Greedy feasible | 2,332 / 3,000 |
| Exact aggregate utility | 273,749 |
| Greedy aggregate utility | 219,674 |
| Difference | 54,075 (+24.6160%; rounded 24.62%) |
| Exact better cases | 986 |
| Reported invariant failures | 0 |
| Search nodes | 42,063 |
| Median planning latency | 5.071 µs |
| p95 | 15.176 µs |
| p99 | 28.178 µs |
| Max | 482.430 µs |

[Latest benchmark JSON](../evidence/qnx-final/20261213T193207673319Z/benchmark.json). [Previous benchmark](../evidence/qnx-final/20261213T190419119159Z/benchmark.json) yielded the same utility/feasibility counts with median 6.738 µs and p99 61.242 µs. Repeated seed is reproducibility evidence, not independent statistical replication. Latencies vary. Zero reported invariant failures is not a proof of universal correctness, and the utility is an abstract score, not yield or revenue.

## 3. Survivability Atlas

The native atlas evaluates 7 transfer-delay values by 9 deadline values, a total of 63 model cells. Each cell records feasibility, verified state and admitted utility; infeasible cells are expected. [Latest atlas](../evidence/qnx-final/20261213T193207673319Z/atlas.json). It is a model sensitivity sweep, not 63 physical or runtime trials.

## 4. QNX scheduling comparison

Updated runtime compares inherited priority (10) with recovery priority (11), leaving background CPU workers at inherited priority. Same balanced scenario, 100 ms tick, stress workload and deadlines, alternating trial order; 10 attempts per group.

| Metric | Equal priority | Isolated |
|---|---:|---:|
| Attempts | 10 | 10 |
| Verified success | 7 | 7 |
| Confirmed runtime failure | 3 | 2 |
| Startup failure, no trace | 0 | 1 |
| Median maximum lateness, successful runs only | 41.191 ms | 42.507 ms |

[Comparison report](../evidence/qnx-scheduling/20261213T192737432184Z/report.json), [isolated-10 stderr](../evidence/qnx-scheduling/20261213T192737432184Z/isolated-10.stderr.txt). Isolated-10 reported heartbeat startup timeout, so its configured mode could not be confirmed in a trace. It remains an unsuccessful attempt, not an excluded success. Priority isolation did **not** demonstrate an improved pass rate or median lateness in this experiment. The sample is small, host/guest scheduling variability is uncontrolled, and successful-run latency summaries exclude failed runs. No causal conclusion about QEMU or Windows is established. Further work: startup synchronization, scheduling analysis, controlled CPU affinity/load and hardware-in-the-loop experiments with independent interlocks.

## 5. Host tests

Fresh Linux regression against this submitted source: 14/14 passed, including independent small-instance search oracle, certificate mutations, runtime, atlas and SSH bridge substitute. JavaScript syntax passed. See [release host log](../evidence/release-host-tests.txt). Earlier host logs and UI screenshots are historical and are not native evidence. No fresh QNX execution was performed during repository packaging; the native results above are retained from the entrant's actual target.
