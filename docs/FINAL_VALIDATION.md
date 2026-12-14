# Final QNX regression (MOIRAI UI 3.12)

The release includes `tools/final_validation.py`, a standard-library validation tool that exercises the already-running local dashboard API using the same QNX SSH transport as the browser. It tests the renewable-lease runtime, scenario planning and atlas backend without modifying the implementation.

1. Keep or start the single QNX VM. Stop the dashboard before rebuilding if a fresh build is needed; run `scripts\build-deploy.cmd` from Command Prompt and confirm successful deployment. Then run `scripts\start-dashboard.cmd` and leave it open.
2. In another Windows Command Prompt, `cd /d C:\moirai` and run `py -3 tools\final_validation.py` (or `python tools\final_validation.py`).
3. Do not use `--host-test` for competition evidence. Native mode refuses a host-only status and checks the QNX platform label and renewable-lease metadata on each run. Report and raw API output, including failed checks, are saved in a timestamped subdirectory of `evidence/qnx-final/`. Seven execution traces are exported as JSONL and certificates as JSON when the API returns them. Repeat runs create new directories, never overwrite previous evidence. A test failure is not a reason to hide its trace.
4. The suite checks 20 cases: target status, scenario admission, blocked run rejection, four robust profiles, three normal runs, three stress runs, one robust buffer-loss run, 63-cell atlas and 3,000-case benchmark. All are model-relative, not industrial or worst-case timing certification.

Host validation of the script and v2.1 backend: 20/20 API checks passed on Linux POSIX, and clean `make test` passed 14 tests. Native execution has been performed: original 19/20, updated 18/20; see [RESULTS.md](RESULTS.md) for failures and retained logs. This script does not establish binary provenance or test every browser interaction. It assumes the locally running server and VM are trusted.
