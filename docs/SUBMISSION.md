# Competition submission kit — MOIRAI

## Project title and category

MOIRAI — The Threads of Survival. **Robotics & Medical** (industrial robotics, reliability-critical experimental software).

## Short pitch

A recovery-aware admission controller and contingency compiler that runs on QNX 8.0, selecting recoverable work and executing independently verified local recovery policies after a real coordinator failure.

## Project description (ready to adapt for the form)

A software crash does not undo a physical operation. In semiconductor-inspired robotic processing cells, unfinished wafer movements can have deadlines and compete for a shared robot and limited compatible buffers. MOIRAI explores making recovery feasibility part of the admission decision rather than an afterthought.

The C++17 engine distinguishes mandatory in-flight obligations from optional new jobs, uses exact constrained search to choose the highest-utility feasible admitted set, and compiles timed recovery policies. A robust mode selects one admitted set across observable delay and buffer-loss profiles. An independent verifier rejects invalid model policies. Separate feeder, chamber, transfer and buffer processes retain their preloaded policies, wait for a shared renewable lease to expire and execute after the coordinator is actually terminated. The Windows/Linux host dashboard replays recorded events and exposes planning, policy verification, the Survivability Atlas and experiments.

MOIRAI was cross-compiled using QNX SDP 8.0 `q++ -Vgcc_ntox86_64` and executed on QNX 8.0.0 x86-64 QEMU. `src/runtime.cpp` implements private QNX channels, pulse notifications and absolute monotonic timers (`ChannelCreate`, `ConnectAttach`, `SIGEV_PULSE_INIT`, `timer_create`, `timer_settime`, `MsgReceivePulse`), plus verified scheduling configuration with `pthread_setschedparam`. `scripts/build-deploy.cmd` builds and smoke-tests the native binary; `tools/qnx_bridge.py` invokes it on the guest over SSH. Native target identity, traces, benchmark and failed experiments are in `evidence/qnx-final/` and `evidence/qnx-scheduling/`.

In a seeded 3,000-case native benchmark, exact search achieved aggregate abstract utility 273,749 versus 219,674 for our greedy baseline (+24.62%), with 986 improved cases and zero reported planner invariant failures. The latest native suite passed 18 of 20 checks, including all 17 non-stress checks; two stress checks failed. A 20-trial scheduling comparison found 7/10 successful attempts in both modes. MOIRAI reports failures instead of certifying incomplete recovery. These are synthetic and QEMU measurements, not industrial performance or safety guarantees.

The project is a research prototype, not production equipment control. Future work includes startup and runtime timing characterization, richer state observation, distributed fencing and hardware-in-the-loop validation. The repo provides source, build/run instructions, MIT license, experimental evidence and a reproducible codelab.

## Public repository and video checklist

- [ ] Confirm eligibility, development dates and the exact submission deadline from the official event page. The project was developed during the specified period according to the project history; entrant must confirm dates and any applicable AI/third-party terms.
- [ ] Review asset rights and [ASSETS.md](ASSETS.md); confirm permission for all material before making it public.
- [ ] Create a public repository with this package's contents at its root; root LICENSE must be detected. Do not publish SDK images, keys, credentials or historical backups.
- [ ] Confirm README renders and clone/build instructions are accessible. CI is host-only, native proof is separately linked.
- [ ] Record actual QNX target and dashboard operation, not a mockup. Keep video under 3 minutes, no unlicensed music or unauthorized third-party media/trademarks. Upload publicly to YouTube and verify link while signed out.
- [ ] Paste public repository URL, public video URL, choose Robotics & Medical, supply description and QNX evidence references. For tutorial bonus, use public `docs/CODELAB.md` URL if eligible and rehearsed. Submit and verify receipt.

No public repository, video, competition entry or bonus claim is created by this ZIP.
