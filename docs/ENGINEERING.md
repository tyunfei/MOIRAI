# Engineering design and verification

## Problem and research positioning

Semiconductor cluster tools have time-constrained wafer residency, and disruptions can strand work-in-progress. A recovery schedule needs to respect transfer-robot exclusivity, destination compatibility and finite storage. MOIRAI models a simplified instance of that problem. The proposal combines recovery-aware admission, profile-conditioned exact contingency compilation, independent verification and post-coordinator local execution. The individual techniques (constraint scheduling, fault recovery, timed control) are established; this is an original prototype, not proof of a world first.

Background reading (not a claim that MOIRAI reproduces a particular manufacturing process):
- ABB, *Value of Reliability*, industrial reliability survey: https://new.abb.com/motion/value-of-reliability
- Siemens, *The True Cost of Downtime*: https://www.siemens.com/global/en/products/services/digital-enterprise-services/analytics-and-artificial-intelligence-services/senseye-predictive-maintenance/true-cost-of-downtime.html
- *Scheduling a dual-arm robotic two-cluster tool in the event of a process module failure* (Expert Systems with Applications, 2026): https://www.sciencedirect.com/science/article/abs/pii/S0957417425030313 — a directly related recovery-scheduling approach; MOIRAI differs in its common-set admission and native process execution demonstration.
- *Scheduling Cluster Tools in Semiconductor Manufacturing: Recent Advances and Challenges* (2018): https://researchwith.njit.edu/en/publications/scheduling-cluster-tools-in-semiconductor-manufacturing-recent-ad/
- *Scheduling of Single-Arm Cluster Tools with Residency Time Constraints and Chamber Cleaning Operations* (2021): https://www.mdpi.com/2076-3417/11/19/9193
- US Patent 12,666,911 (2026), Automated material handling system for use in power outage recovery: https://patents.justia.com/patent/12666911 — related stranded-wafer recovery, distinct hardware setting.
- QNX native APIs: [ChannelCreate](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/c/channelcreate.html), [timer_create](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/t/timer_create.html), [timer_settime](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/t/timer_settime.html), [MsgReceivePulse](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/m/msgreceivepulse.html).

## Model

The input begins `MOIRAI1 slots available_bitmask extra_delay number_of_jobs`, then one line per job: `ID ready deadline transfer_duration allowed_buffer_mask utility mandatory_flag`. Time is an integer tick. Bit 0 represents slot 1, bit 1 slot 2. `mandatory=1` represents work already in process; optional jobs represent proposed admissions. A selected job must be recovered; a deferred optional job has not been started. A blocked mandatory set is a diagnosed infeasible state, not a command to abandon wafers.

A job i assigned to slot b starts at time t_i, with effective transfer duration d_i + delta. Chamber readiness occurs at t_i-1, transfer end at t_i+d_i+delta, buffer capture at end+1. Require t_i >= ready_i+1 and end+2 <= deadline_i (one tick of slack beyond capture). Robot transfers cannot overlap, with one tick of separation. A compatible available slot is exclusively reserved through recovery. Each mandatory job must be included. Maximize sum of admitted job utilities (all positive integers).

### Exact search

The depth-first planner enumerates job order and slot assignment. It schedules each next transfer as early as release and previous robot reservation permit. For a fixed job order and slot assignment, moving a start earlier cannot violate a later release or deadline and cannot reduce later available robot time. Thus the earliest-start representative suffices for that order. Every subset/order/assignment is represented by some search path; a feasible partial path can be accepted only when all mandatory jobs are covered. A simple optimistic utility bound prunes paths whose remaining utility cannot beat the incumbent. This is finite exponential search (up to 6 jobs), not an industrial-scale solver or an asserted worst-case real-time planning guarantee.

The independent verifier checks ranges, uniqueness, resource compatibility, mandatory coverage, deadlines, durations, separation and claimed utility. It verifies feasibility rather than optimality; the independent Python test oracle searches all discrete starts and destinations to test solver optimality on 180 generated small cases. It also checks mutated certificates (incorrect utility, slot reuse, overlap, omitted mandatory job, invalid index and duplicate).

### Robust admission (two-stage recourse)

Let S be a finite catalogue of profile scenarios with matching job identity, utility and mandatory flags. Select a common set X containing all mandatory jobs such that for each profile s in S there exists a feasible schedule P_s that covers exactly X. Enumerate candidate subsets and solve each profile with selected jobs marked mandatory. The maximum-utility feasible common set is returned with independently checked per-profile schedules. Profiles must be resolved before arming; a policy cannot adapt to an unobserved mid-recovery fault. This is not nonanticipative distributed policy synthesis for arbitrary partial observations.

Example: both wafers yield nominal utility 160. Either single-buffer-loss profile allows only one wafer; the robust common set is WAFER_A (utility 90). This is an explicit resilience/throughput trade-off, not a claim that all faults are simultaneously tolerated. Dashboard profiles are current state, +1 transfer tick, and each currently available individual buffer lost (not combinations).

## Execution contract

1. A validated finite schedule is projected into feeder, chamber, transfer and buffer event lists. The harness forks agents with these immutable policies already in memory. The coordinator sends a one-byte arm token through dedicated pipes; agents acknowledge readiness before the common lease guard expires. (The coordinator does not dynamically distribute policies or elect successors.)
2. The harness terminates and reaps the coordinator with SIGKILL. In v2, the coordinator renews a common atomic lease in shared memory. The harness waits for four renewals and terminates the coordinator. Agents independently wait for expiry of the last lease, then check local shared readiness/completion flags before transfers and captures. No further recovery commands from the harness occur. This is a controlled single-coordinator SIGKILL experiment, not a general distributed failure detector.
3. Under QNX, each agent owns a private channel, local connection and monotonic timer; the timer produces native pulses. Under POSIX Linux the clock uses absolute nanosleep. The simulated transfer end never precedes the actual start plus model duration.
4. Each agent writes a fixed-size record to an observation-only pipe. The harness checks that the coordinator died before activation, event signatures match the policy, prerequisites precede transfers, transfers last at least their modeled duration, captures follow transfers and meet their deadlines, and robot work does not overlap. Any violation is reported as a failed trace. The harness does **not** enforce actual physical interlocks; the model is a discrete-event test, not machinery control.
5. `tools/verify_trace.py` separately validates exported event signatures, chronology, per-agent PIDs, timing, maximum lateness, deadlines and ordering. Printed timestamps have finite decimal precision; the checker allows 0.015 ms for rounding only. Imported traces are not cryptographically authenticated. Native runtime verification uses raw nanoseconds.

## Experimental design

The seeded benchmark uses 3,000 synthetic instances (2–5 jobs, 3 slots, random durations, releases, deadlines, compatibility and utility, one mandatory job, 0–2 ticks delay; some cases lose a buffer). It compares the exact optimizer against a mandatory-first, earliest-deadline greedy scheduler using the first available compatible slot. Both are judged by the same independent verifier. Feasibility counts, admitted utility (zero if no valid plan), better cases, invariant violations and planning timings are printed. The baseline is not a state-of-the-art fab scheduler. Seeds and generation code are published; changes to the distribution can change results. Host and native QEMU timings are separate empirical observations, not worst-case bounds. See [RESULTS.md](RESULTS.md) for final native data, failed trials and scheduling experiment. CPU stress is two busy child processes, not a calibrated load or single-core isolation test.

## Failure contract / exclusions

The scope is coordinator termination **after arming** and known profile changes before arming. Every recovery agent remains alive, model state is fresh and time shared on a single OS instance, slots retain availability, and actual event timing must remain within the observed guards. Real plant deployment needs hardware sensors, independent safety-rated PLCs/interlocks, device drivers, restart/state reconciliation, clock/lease protocols, fault analysis and certification. A global power failure cannot be recovered by software alone. A scenario may be infeasible even for existing mandatory work. Model verification is not safety certification.
