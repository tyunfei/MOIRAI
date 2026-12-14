# Codelab — Make a recovery policy outlive its coordinator

**Audience:** C++ and embedded developers new to QNX 8.0. **Goal:** compile, independently verify and execute a finite recovery policy after killing a supervisory process. You will compare feasible planning with observed runtime outcomes. This is a simulated semiconductor cell, not a real robot controller.

## 0. Set up the native target

Follow [QNX.md](QNX.md) to obtain your own SDP 8.0 and QEMU guest. Start the guest, set up trusted loopback SSH, and run `scripts\build-deploy.cmd` in Windows CMD from the repository root. Expect a QNX 8.0.0 x86_64 identity, successful compilation, a verified balanced policy and successful normal execution. If any step fails, resolve the actual error; do not replace the target output with host results. Keep the VM running. The native setup/build workflow and the CLI planning, valid-policy verification, deliberately invalid-policy rejection, normal recovery and 3,000-case benchmark exercises were rehearsed on the entrant's QNX 8.0.0 x86-64 guest. Dashboard/API exercises are covered by the retained native validation suites; the complete interactive tutorial has not been separately rehearsed end to end.

## 1. Understand recoverability

On the QNX guest console:

```sh
cd /tmp/moirai
cat balanced.smoke.txt
./moirai plan balanced.smoke.txt balanced.smoke.policy
./moirai verify balanced.smoke.txt balanced.smoke.policy
```

Expected: both WAFER_A (mandatory) and WAFER_B (optional) admitted, utility 160, verified plan. The scenario uses two available slots (`3` bitmask), a single transfer resource, model deadlines and positive utilities. Open `scenarios/default.txt` in the host repo to see a tighter deadline. With dashboard preset Deadline conflict, B is deferred; compare with Balanced production. A mandatory job cannot silently be dropped by the solver.

## 2. Verify rather than trust the optimizer

In the QNX console, create an invalid copy without altering the valid plan:

```sh
printf 'PLAN1 1 999 2\n0 0 1 4\n1 1 5 8\n' > invalid.policy
./moirai verify balanced.smoke.txt invalid.policy
```

Expected (confirmed in the native CLI rehearsal): `{"valid":false,"reason":"incorrect utility"}`. The verifier is in `src/verifier.cpp`; it checks the model constraints independently of search. It does not prove optimality, physical safety or source provenance.

## 3. Compile robust admission

In Windows CMD, start `scripts\start-dashboard.cmd`. Open http://127.0.0.1:8765 and click the sphere. Confirm QNX CONNECTED. Select Balanced production and compile. Enable robust admission, compile again, and inspect the profile choices. Expected nominal utility 160 versus robust utility 90: only the mandatory wafer can be selected across all enumerated single disturbances. Select a buffer-loss profile before executing. Robust planning does not imply adapting to an unknown fault after arming.

## 4. Observe native QNX process survival

Turn robust mode off and compile Balanced production. Run coordinator termination and inspect the trace, or directly in the guest console:

```sh
./moirai run balanced.smoke.txt balanced.smoke.policy 100
```

The coordinator is really killed and reaped. Independent processes, with preloaded policies, wait for lease expiry and execute modeled actions. Check the coordinator PID differs from agent PIDs, both `BUFFER_CAPTURE` events exist and summary is `valid:true`, `platform:qnx-native-pulse`. A failed trace remains a failure. Read the `Clock` implementation in `src/runtime.cpp` for the private channel, timer pulse and absolute monotonic wait under `__QNXNTO__`.

## 5. Check and replay evidence

You can first verify a retained successful QNX certificate from the repository root without starting a VM:

```cmd
py -3 tools\verify_trace.py evidence\qnx-final\20261213T193207673319Z\normal-1-certificate.json
```

On Linux/WSL, use `python3` and forward slashes. A valid certificate demonstrates structural and timing consistency of the retained trace, not cryptographic provenance or a new native execution.

Export a certificate from a dashboard run. In Windows CMD:

```cmd
py -3 tools\verify_trace.py PATH_TO_EXPORTED_CERTIFICATE.json
```

Replace the path with the exported file. In a copy, change a capture timestamp to exceed its deadline; the checker should reject it. Do not change original evidence. The 3D cell replays these events; it is not a live robot or an authenticated telemetry stream.

## 6. Explore timing and optimization

Run the dashboard Atlas and benchmark. Expected atlas dimensions: 7 x 9 model cells; benchmark: 3,000 synthetic cases, seed 42. Read [RESULTS.md](RESULTS.md) for measured outcomes. With no simultaneous dashboard request, try `./moirai run balanced.smoke.txt balanced.smoke.policy 100 stress` in the guest. Keep failed runs. To compare priorities stop dashboard and run `py -3 tools\compare_scheduling.py --repeats 10` from host CMD. The retained comparison showed 7/10 successful in each mode, so no improvement was demonstrated.

## 7. Reflect

Why does earliest start suffice for a fixed job order in this bounded model? What happens if slots can be reused, duration varies or actual equipment state is unknown? Why must the verifier refuse an incomplete trace? Explore additional scenarios on the portable Linux host with `make test` and the README CLI examples. Next steps are state reconciliation, controlled timing studies and hardware-in-the-loop validation with independent interlocks. Do not use this prototype to control real equipment.
