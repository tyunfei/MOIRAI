# QNX 8.0 — reproduce native execution

## 1. Prerequisites

Obtain your own noncommercial QNX Everywhere SDP 8.0 and supported x86-64 QEMU target image from [QNX Everywhere](https://qnx.software/en/developers/get-started/qnx-everywhere). Follow the [QNX SDP quick start](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.qnxsdp.quickstart/topic/about.html). Install QEMU, Python 3.10+, Windows OpenSSH Client, and a browser. The tested target is QNX 8.0.0 x86_64 and the Windows toolchain variant `gcc_ntox86_64`. No proprietary SDK, disk image, license or SSH key is shipped.

The supplied CMD helpers assume:

| Item | Default |
|---|---|
| SDP | `C:\qnx800` |
| QEMU executable | `C:\Program Files\qemu\qemu-system-x86_64.exe` |
| Target disk | `C:\qnx800\images\qemu\qemu\output\disk-qemu.vmdk` |
| SSH | `qnxuser@127.0.0.1`, port `2222` forwarded to guest port `22` |
| Private key (outside repo) | `C:\QNXWorkspace\moirai_vm_key` |

Adjust local paths in the CMD scripts if needed; bridge and comparison tool assume that loopback SSH endpoint and guest username. For a different endpoint adapt `tools/qnx_bridge.py` and `tools/compare_scheduling.py` or use the manual CLI path. Use a trusted local guest only.

## 2. Boot and authenticate (Windows CMD)

Run `scripts\start-qnx.cmd` only if your VM is stopped. Never run two VMs using the same writable disk. The tested helper uses TCG, `-smp 2`, 4096 MB RAM, and `hostfwd=tcp:127.0.0.1:2222-:22`. Follow your image's setup to enable SSH and create/confirm `qnxuser`. Verify the guest host-key fingerprint out of band before trusting it. Create the external key directory and key only if absent; never overwrite an existing key:

```cmd
mkdir C:\QNXWorkspace
ssh-keygen -t ed25519 -f C:\QNXWorkspace\moirai_vm_key
```

The supplied unattended scripts require a usable noninteractive identity (e.g. SSH agent or a dedicated passphrase-free key restricted to this disposable local VM). Keep its private half private. Install only the public key via a trusted guest connection:

```cmd
type C:\QNXWorkspace\moirai_vm_key.pub | ssh -m hmac-sha2-256 -p 2222 qnxuser@127.0.0.1 "umask 077; mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
ssh -i C:\QNXWorkspace\moirai_vm_key -o BatchMode=yes -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -m hmac-sha2-256 -p 2222 qnxuser@127.0.0.1 uname -a
```

Expected platform: `QNX ... 8.0.0 ... x86_64`. Do not disable host-key verification. If authentication fails, resolve it before building.

## 3. Build and deploy

From the repo root in Windows CMD, stop previous dashboard requests and run:

```cmd
scripts\build-deploy.cmd
```

The script calls `qnxsdp-env.bat` and compiles all six translation units using `q++ -Vgcc_ntox86_64 -std=c++17 -D_QNX_SOURCE -O2 -Wall -Wextra -Wpedantic`. It stages the native executable at `/tmp/moirai/moirai.new`, plans, verifies, evaluates the atlas and executes a normal native smoke test at 100 ms/tick, then replaces `/tmp/moirai/moirai` only after success. It retains the previous executable when present. If the guest is rebooted and `/tmp` is cleared, redeploy. For exact compiler identification, run `q++ -V` in the SDK environment and record output.

## 4. Direct native CLI proof

In the QNX guest console (not Windows CMD):

```sh
cd /tmp/moirai
uname -a
./moirai plan balanced.smoke.txt balanced.smoke.policy
./moirai verify balanced.smoke.txt balanced.smoke.policy
./moirai run balanced.smoke.txt balanced.smoke.policy 100
./moirai benchmark 3000 42
```

Look for distinct agent PIDs, `COORDINATOR_KILLED`, `platform:qnx-native-pulse`, `lease_mode:renewable-shared`, both captures and `valid:true`. Failures may occur, particularly with `stress`; preserve output rather than replacing it. For comparison add `stress` to the run command, or prefix `MOIRAI_EQUAL_PRIORITY=1` for inherited priority. Default native mode requests inherited priority +1 for recovery agents. Configuration errors fail explicitly.

## 5. Dashboard and verification

On Windows CMD: `scripts\start-dashboard.cmd`. Open http://127.0.0.1:8765 and enter Mission Control through the sphere. Check the QNX connection indicator. Choose Balanced production, compile and execute; inspect trace verification and replay. Export a certificate and independently check it on the host:

```cmd
py -3 tools\verify_trace.py PATH_TO_EXPORTED_CERTIFICATE.json
py -3 tools\final_validation.py
```

Run the validation from a second CMD while the dashboard runs; no simultaneous UI experiments. For scheduling comparison, stop the dashboard and run `py -3 tools\compare_scheduling.py --repeats 10`. Raw outcomes are timestamped under `evidence/`. Imported traces are not authenticated by the checker.

## 6. SDK-enabled Linux host alternative

Source your actual `qnxsdp-env.sh`; `q++ -V` lists compiler variants. `make qnx QNX_VARIANT=gcc_ntox86_64` builds the native executable. With a trusted SSH connection to your own target, manually transfer it and a scenario, run `plan`, `verify`, `run` and `benchmark` as above. The historical `tools/qnx_capture.sh USER@TARGET` helper also exists; it is not the Windows-tested path and stops on failure. Use a fresh working copy for this helper so it does not overwrite earlier `evidence/qnx/` files. `make` alone builds POSIX, not QNX.

## 7. Evidence and boundaries

Native QNX build and execution have been demonstrated in the supplied evidence. See [RESULTS](RESULTS.md) and [ENGINEERING](ENGINEERING.md). Under CPU stress the prototype can exceed timing bounds or fail to initialize its heartbeat; these are reported failures. It does not guarantee real-time worst-case behavior or physical safety.
