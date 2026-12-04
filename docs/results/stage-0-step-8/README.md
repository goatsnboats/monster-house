# Stage 0, Step 8: ready for the Pi

> **Status:** Draft: the setup is written and checked as far as possible without a Pi; the real run is [UT-006](../../user-tests.md#ut-006) · **Date:** 2026-11-30 · **Plan:** [Step 8](../../stage-0-plan.md#step-8--ready-for-the-pi-february) · **Requirements:** EYE-012, EYE-013, SYS-039 (question below) · **Interfaces:** [ICD-013](../../interfaces/ICD-013-compute-platform.md)

**Done when:** the setup is documented well enough to run the moment the Pi arrives.

## Summary

**Written and dry-run tested, 2026-11-30.** `deploy/eye-pod/` holds a script run from the
desktop (`install.sh`) and one that runs on the Pi (`setup.sh`). Together they turn a
fresh Raspberry Pi OS Lite (64-bit) into an eye pod: the eye full screen at boot through
KMS/DRM (no desktop), no text, no cursor, restarted if it stops. The first-install
checklist is [First install: the one-eye test](../../guides/one-eye-install.md).
The README there walks through flashing with Raspberry Pi Imager.

**Not yet run on a Pi:** there isn't one. The first real run is UT-006, in Stage 1.

## What was checked without a Pi

| Question | Finding | How |
|---|---|---|
| Which Raspberry Pi OS? | Trixie (Debian 13) since October 2025, Python 3.13; Raspberry Pi says to start new installs on it ([Raspberry Pi news](https://www.raspberrypi.com/news/trixie-the-new-version-of-raspberry-pi-os/)) | documented, 2026-11-30 |
| Does pygame-ce have a Pi build? | Yes: 2.5.8 for Python 3.11 and 3.13, arm64 | documented (PyPI), 2026-11-30 |
| Can it draw with no desktop? | Yes, probably: its bundled SDL 2.32.10 has the **kmsdrm** driver (`KMSDRM_VideoInit`; loads `libgbm.so.1`, `libdrm.so.2`) | measured: wheel downloaded, sha256 matched PyPI, library inspected (not run) |
| Do moderngl and glcontext have Pi builds? | **No** (PC builds only), so `setup.sh` installs a compiler and the OpenGL/EGL headers and builds them on the Pi | documented (PyPI), 2026-11-30 |
| Does the setup do what it says? | `--dry-run` shows every step, changes nothing, refuses bad input; the pod's pins match the project's; the eye imports only what `install.sh` copies | measured: `tests/test_eye_pod_setup.py` (5 tests) |
| Still unknown | moderngl building and opening GLES 3.1 under kmsdrm; frame rate; boot time; Python 3.13 | needs the Pi (UT-006) |

## Calls made without asking

- **The eye runs as the Imager's user** (`monster`), as a system service, not as root.
- **Code is copied from the desktop with rsync** rather than cloned on the Pi, so the Pi
  needs no Git credentials.
- **The boot line** gains `vt.global_cursor_default=0 consoleblank=0 quiet logo.nologo`,
  with a backup of the original.
- **The checklist starts with the small left window.**

## Open questions for the owner

1. **SYS-039 says Bookworm and Python 3.11.** Move it to Trixie (Python 3.13), the current
   release? The scripts work with either.
2. **The broker for the pods.** In Stages 1-2 Mosquitto runs on the desktop and listens
   only on itself. The pods need to reach it: a lighthouse proposal before Stage 1 (with
   007, Mosquitto as a user unit).

## Tests

All tests pass; the requirements checker reports 0 errors. New: `tests/test_eye_pod_setup.py`.

## Try it yourself

**Where:** on `lighthouse`, as `dev`, in `~/dev/monster-house`.

```bash
bash deploy/eye-pod/setup.sh --side left --broker 192.168.1.20 --user monster --dry-run
```

## Updates
