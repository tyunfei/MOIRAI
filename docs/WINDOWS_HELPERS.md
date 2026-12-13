# Windows helper scripts (incremental developer update)

These scripts use the installation paths established for this laptop. They do not reinstall anything and do not include credentials or private keys. Edit the paths if using another setup.

- `scripts\start-qnx.cmd`: run only when the VM is stopped; never start two QEMU instances against the same virtual disk.
- `scripts\start-dashboard.cmd`: start the local dashboard when QEMU and the deployed binary are available. Stop the previous dashboard with Ctrl+C before starting another.
- `scripts\build-deploy.cmd`: run when changing C++ or restoring a missing binary after a VM reboot. Stop dashboard requests first. It builds, uploads a staged executable, checks a balanced policy and executes a native smoke experiment before replacing the target executable. It keeps the previous target binary when present. It does not touch the evidence folder. The staging smoke trace is printed to the console, not stored as official benchmark evidence.

All commands should be run from Windows Command Prompt, not the QNX SSH shell. The dashboard stays on loopback and the SSH host key is checked. Keep the dedicated key outside the repository. This update fixes query-string handling for dashboard GET routes, including the earlier UTM link problem. The C++ runtime and UI are otherwise unchanged. The Windows build/deploy and dashboard scripts have been used successfully on the entrant’s QNX environment. See [QNX.md](QNX.md) and [RESULTS.md](RESULTS.md).
