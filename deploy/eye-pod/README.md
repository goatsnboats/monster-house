# deploy/eye-pod — putting an eye on a Raspberry Pi

Turns a fresh Raspberry Pi OS Lite (64-bit) on a Pi 5 (1GB) into an eye pod: the eye
renderer full screen at boot, with no desktop, no text and no cursor, restarting itself
if it stops (Stage 0 Step 8; ICD-013). Written before any Pi is owned: the first real run
is the device test [UT-006](../../docs/user-tests.md#ut-006).

| File | What it is |
|---|---|
| `install.sh` | Run **on the desktop**: copies the eye's code to the Pi and runs the setup there |
| `setup.sh` | Runs **on the Pi** (install.sh starts it): packages, Python, boot line, the `monster-eye` service |
| `requirements-pod.txt` | The packages the eye needs, with the project's pins |

## 1. Flash the SD card (Raspberry Pi Imager, on any computer)

- **Device:** Raspberry Pi 5. **OS:** Raspberry Pi OS (other) → **Raspberry Pi OS Lite (64-bit)**.
  Since October 2025 that is Debian 13 "Trixie", with Python 3.13 (see "Open question").
- **Settings** (the gear, or "Edit settings"):
  - hostname `eye-pi-left` (or `eye-pi-right`)
  - username `monster`, and a password you keep
  - Wi-Fi: the home network
  - **SSH: on, public-key only.** Paste the desktop's `dev` key: on `lighthouse`, as `dev`,
    `cat ~/.ssh/id_ed25519.pub`. That's what lets `install.sh` reach the Pi.
- Boot the Pi and wait a minute. From the desktop: `ssh monster@eye-pi-left.local true`
  should work without a password.

## 2. Install the eye (from the desktop)

On `lighthouse`, as `dev`, in `~/dev/monster-house`:

```bash
deploy/eye-pod/install.sh --side left --pi monster@eye-pi-left.local --broker <broker address> --dry-run
deploy/eye-pod/install.sh --side left --pi monster@eye-pi-left.local --broker <broker address>
```

The first line shows the plan and changes nothing. The second copies the code and runs
the setup; `sudo` on the Pi asks for the `monster` password. It takes a few minutes, most
of it building moderngl (it has no ready-made build for the Pi). Then reboot the Pi once:
`ssh monster@eye-pi-left.local sudo reboot`. The eye appears full screen at boot.

Run `install.sh` again after any code or config change (rotation, mirroring, brightness
in `config/site.yaml`): it copies only what changed and restarts the eye.

**The broker address.** In Stages 1-2 the brain and Mosquitto run on the desktop, which
today listens only on itself (127.0.0.1, machine rule). Before a pod can listen to the
brain, Mosquitto must also listen where the Pis can reach it: that needs a lighthouse
proposal (with 007, Mosquitto as a user unit). Until then, any address works for a first
test: the eye wanders and blinks on its own when it can't reach the brain (EYE-006).

## 3. Check it (on the Pi)

```bash
systemctl status monster-eye          # running?
journalctl -u monster-eye -f          # its log (it never shows errors on the screen)
```

## What setup.sh changes on the Pi

- Packages: Python, a compiler, the OpenGL/EGL headers, `libgbm1`, `libdrm2`.
- `~/monster-house/.venv`, with `requirements-pod.txt`.
- `/boot/firmware/cmdline.txt`: adds `vt.global_cursor_default=0 consoleblank=0 quiet
  logo.nologo` (a backup is kept as `cmdline.txt.before-monster`).
- `/etc/systemd/system/monster-eye.service`: runs
  `python -m eyes --side <side> --projector --fullscreen --host <broker>` as `monster`, with
  `SDL_VIDEODRIVER=kmsdrm` (full screen with no desktop), and restarts it if it stops.

To undo: `sudo systemctl disable --now monster-eye`, remove the unit file, and put the
backup `cmdline.txt` back.

## Checked so far (2026-11-30, without a Pi)

- **pygame-ce** 2.5.8 has a Pi build (Python 3.11 and 3.13). Its bundled SDL 2.32.10
  includes the **kmsdrm** driver: found in the wheel's `libSDL2` (sha256 checked against
  PyPI), loading `libgbm.so.1` and `libdrm.so.2`.
- **moderngl** 5.13.0 and **glcontext** 3.1.0 have **no** Pi build on PyPI (PC only), so
  `setup.sh` builds them on the Pi.
- `setup.sh --dry-run` and the pins are tested (`tests/test_eye_pod_setup.py`).
- **Not checked, needs the Pi:** that moderngl builds and opens a GLES 3.1 context under
  kmsdrm, the frame rate, the boot time, and the Wi-Fi to the broker (UT-006).

## Open question

SYS-039 says Raspberry Pi OS **Bookworm** with Python **3.11**. Since October 2025 the
current release is **Trixie** (Debian 13, Python 3.13), and Raspberry Pi says to start new
installs on it. The scripts don't care which. The code is tested on Python 3.11 only; 3.13 is untested
(it will be on the first Pi, UT-006). The
owner decides whether SYS-039 moves to Trixie.
