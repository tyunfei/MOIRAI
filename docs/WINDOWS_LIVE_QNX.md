# Windows dashboard: direct QNX execution

The release includes a localhost-only Python dashboard that runs the planner, robust planner, recovery and benchmark on the QNX VM via SSH. The visualisation replays returned measured events; it is not a live event stream. Requires Python 3.10+ and Windows OpenSSH Client (already used for your successful scp/ssh commands).

## Setup once (Windows Command Prompt)

Keep QEMU running. Confirm `/tmp/moirai/moirai` exists and is executable in the QNX SSH shell. Keep the dedicated key outside the repository. The following key is for this private loopback-only development VM. If it already exists, do not overwrite it. A passphrase-free key avoids repeated prompts but must be kept private and removed when no longer needed.

```cmd
ssh-keygen -t ed25519 -f C:\QNXWorkspace\moirai_vm_key
```

Use a suitable noninteractive identity (an SSH agent or a dedicated key restricted to this disposable loopback-only VM). Follow the trusted host-key setup in [QNX.md](QNX.md). Install only the public key on the QNX target:

```cmd
type C:\QNXWorkspace\moirai_vm_key.pub | ssh -m hmac-sha2-256 -p 2222 qnxuser@127.0.0.1 "umask 077; mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
```

Enter your QNX password once. Test unattended authentication using the existing trusted host key:

```cmd
ssh -i C:\QNXWorkspace\moirai_vm_key -o BatchMode=yes -o IdentitiesOnly=yes -m hmac-sha2-256 -p 2222 qnxuser@127.0.0.1 uname -a
```

If this fails, stop and investigate the reported SSH error. No password is stored in the application; do not disable host-key verification. Do not commit or share private keys.

## Launch dashboard

```cmd
cd /d C:\moirai
py -3 --version
scripts\start-dashboard.cmd
```

The script falls back to `python` if the Windows Python launcher is absent. Edit installation paths to match your own checkout. Visit http://127.0.0.1:8765 in the browser. Keep this terminal and QEMU open. Confirm `QNX CONNECTED` and the actual uname information. Use Balanced production, compile, terminate coordinator and run, enable CPU stress and repeat, then enable robust admission and select another profile. Run 3,000 cases. Export a certificate for each run. The dashboard checks measured traces independently; a trace failure remains visible and is not replaced with a simulated pass.

The backend uses unique remote temporary directories, fixed commands, bounded waits, trusted SSH host verification, and no password persistence. The final Windows-to-QNX connection and executable have been exercised on the entrant’s VM. See [QNX.md](QNX.md) for current setup and [RESULTS.md](RESULTS.md) for results.
