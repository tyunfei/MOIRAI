# Demonstration video — original storyboard and release note

The table below preserves the original recording plan, not the final edit's exact timings. The final 2:58 widescreen cut uses real interactions with the portable engine and clearly labeled archived native QNX traces and build evidence. Narration is synthetic. It does not include newly captured footage from the QNX guest; acceptance under the target-device footage rule is for the organizers to determine. The entrant reports uploading the video; the public URL has not been supplied for verification.

## Original recording plan

Record actual screen footage on the tested Windows/QNX configuration. Use your voice; no music required. Show the QNX terminal and real dashboard results; avoid unrelated personal information, keys, license details or unauthorized third-party media. Practice the normal scenario first; keep failed experimental evidence in the repository. Use cuts for slow API calls without misrepresenting the recorded run. The times below are edit targets, not measured execution durations.

| Time | Screen/action | Narration |
|---|---|---|
| 0:00–0:17 | Discover sphere, enter Mission Control, show cell | “A software crash does not undo a physical action. In a semiconductor processing cell, unfinished wafers can have deadlines and limited recovery destinations. MOIRAI asks whether recovery is feasible before admitting more work.” |
| 0:17–0:40 | QNX terminal `uname -a`, source native timer branch, actual build command or genuine build log | “Our C++17 engine was cross-compiled with QNX SDP 8.0 for x86-64 QEMU. It uses native QNX channels and monotonic timer pulses, with independent recovery processes. The browser is a host interface; the engine runs on QNX.” |
| 0:40–1:06 | Balanced production compile; deadline conflict; robust profile | “Mandatory work cannot be discarded. Exact search selects a verified recovery plan, respecting deadlines, robot exclusivity and buffer compatibility. Under tighter constraints optional work is deferred. Robust admission selects a common recoverable set across enumerated profiles.” |
| 1:06–1:48 | Return to Balanced, robust off; execute coordinator termination; show native trace PID, captures and verification | “The coordinator is actually terminated. Its renewable lease expires and the independent agents execute their preloaded local policies. Here, the simulated wafers reach their assigned buffers. The dashboard replays recorded events, and a separate checker verifies their ordering and timing.” |
| 1:48–2:16 | Atlas and benchmark; display retained native JSON and failed report | “Our 63-cell atlas explores model sensitivity. Across three thousand seeded cases, exact search improved aggregate modeled utility by 24.62 percent over our greedy baseline, with zero reported planner invariant failures. Our final native suite passed eighteen of twenty checks.” |
| 2:16–2:38 | Scheduling report and startup/prerequisite errors | “Stress tests exposed timing and startup failures. Priority isolation did not improve success rates in this small comparison: seven of ten attempts in both modes. We preserve failures rather than certify incomplete recovery.” |
| 2:38–2:49 | Repo README/evidence and project closing | “MOIRAI is a QNX-native research prototype, not a certified safety controller. The source, native traces, reproducible build and tutorial are available in our public repository.” |

## Recording checks

Ensure actual target status and capture events are visible and legible. Show native `platform:qnx-native-pulse` and `valid:true` in a successful trace. Do not label model imagery as a real fab or imply stress always passes. Verify final video duration and public accessibility before submitting. If the normal demo fails, retain the trace, diagnose and use a genuine successful run rather than simulate or invent results. The source repository is now public at https://github.com/tyunfei/MOIRAI.
