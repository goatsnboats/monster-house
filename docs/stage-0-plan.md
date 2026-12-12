# Stage 0 — Software Prototype on the Desktop

_Goal: by late February, see the whole monster working in software (both eyes on a photo of the house, reacting to pretend visitors) with code ready to copy onto Raspberry Pis. Cost: $0._

Built with Claude Code. Each step below is one Claude Code task (or a few sessions). Tick the boxes as you go.

## Prep (owner)
- [ ] Measure both windows: glass width × height, any fixed dividers, and the floor space behind each.
  _Glass, sills, the right window's divider and the floor behind it done 2026-11-15 ([ICD-011](interfaces/ICD-011-eye-window.md)). Still: divider width, floor behind the left window._
- [x] Note the desktop's operating system.
  _Ubuntu 26.04.1 LTS (read from `/etc/os-release` on 2026-11-18; the owner remembered 24)._
- [x] Install Git, Python 3.11+, Mosquitto and Claude Code on the desktop.
  _All installed (the project's virtual environment pins Python 3.11). Mosquitto 2.0.22 found installed on 2026-11-23, with apt's system service running on port 1883._
- [x] Create a private GitHub repository `monster-house`, and add this starter kit.
  _Done; the repository is also on the NAS (`zobar`), which the gloss review site builds from._

## Step 1 — Project setup (November)
- [x] Folder layout per `docs/architecture.md` §10. One Python virtual environment and a dependency file.
- [x] `shared/`: MQTT topic names and payload schemas for everything in architecture §2–3c.
  _Topic names in `shared/topics.py`. Payloads: dataclasses generated from ICD-001 to ICD-004 into `shared/messages/` by the checker, every payload checked against its ICD ([ADR 0003](decisions/0003-message-schemas.md); done 2026-11-23)._
- [x] Mosquitto running locally, with a config file in `deploy/`.
  _Config and run script in `deploy/mosquitto/`. On the desktop, apt's system service is running on port 1883 (its defaults also mean localhost, no password), and the tests pass against it. To use the project's config instead: `sudo systemctl disable --now mosquitto`, then `deploy/mosquitto/run-dev.sh`._
- [x] A tiny helper to publish and subscribe from the command line, for debugging.

**Done when:** a test message published by one program arrives in another through Mosquitto, using the shared schemas, and `pytest` runs green.
_Done 2026-11-23: `tests/test_mqtt_integration.py` sends an ICD-001 `blink` between two clients and an `expression` between two programs (`shared.mqtt_tool` pub and sub), built and checked by `shared/messages`; 132 tests pass._

## Step 2 — Eye renderer, first version (November)
- [x] **Renderer trial (about a day):** Build the same minimal eye (sclera, iris, pupil, lids) two ways, as Python + OpenGL shaders (`moderngl` + `pygame-ce` window) and as Godot. Compare smoothness, ease of iterating on the look, and the path to Pi 5 (GLES 3.0, no desktop environment, low memory). Write up the recommendation, and the owner picks one.
  _Done 2026-11-08: [TS-002](trades/TS-002-eye-renderer.md) ([results](trades/results/TS-002/README.md)). The owner chose Python + moderngl + pygame-ce ([ADR 0002](decisions/0002-eye-renderer.md))._
- [x] Full eye matching `docs/reference/eye-sketch.html`: layers, bold outline, catchlight, sparkle, lids with the lower-lid smile.
  _Done 2026-11-18 (`eyes/`, `python -m eyes --side left`)._
- [x] Expressions from the table in architecture §2, eased smoothly. Blinks on command, plus a fallback timer.
  _Commands come from the keyboard until the MQTT listener exists. The fallback starts after 5 s of silence until TBD-023 sets it._
- [x] Per-eye config: window size, eye placement, rotation 0/90°, mirroring, brightness.
  _From `config/site.yaml` (ICD-015) and the theme's colors (ICD-005)._
- [x] Listens to `monster/eyes/*` and `monster/theme`; publishes its online/offline status.
  _Done 2026-11-23 (`eyes/link.py`): messages checked by `shared/messages`, theme switched while running, "offline" by MQTT last-will if the eye vanishes. Drive it by hand with `shared.mqtt_tool` (see `eyes/README.md`)._
- [ ] 60 fps measured on the desktop's GPU. _The `dev` account can now reach the GPU (NVIDIA RTX 5060 Ti, 2026-11-23), but only offscreen, where there's no vsync to measure against. Needs the eye in a real window on the desktop: `.venv/bin/python -m eyes --side left --seconds 20`._

**Done when:** two eye windows open on the desktop, each shaped like its real window. They blink, change expression on command, and glide to look-at points sent over MQTT, at a steady 60 fps.
_Still to check (deferred by the owner, 2026-11-23): both eyes in real windows at the desktop screen, driven over MQTT, with the 60 fps measurement above ([UT-001](user-tests.md#ut-001)). Everything else in Step 2 runs and is tested; the eye shape is a per-eye setting, `square` by default (owner, 2026-11-23; `eye_shape` in `config/site.yaml`)._

## Step 3 — Pretend visitors / fake radar (December)
- [x] A top-down view of the walk, steps and sidewalk (rough dimensions, adjustable).
  _`python -m sim.fake_radar`; layout in `sim/fake_radar.yaml`, the radar's position and door blind spot in `config/site.yaml` (2026-11-23)._
- [x] Drag up to 3 "kids" with the mouse. Add/remove kids.
- [x] Publishes exactly the topics and units ESPHome's LD2450 component will (mm, radar-relative), at about 10 Hz.
  _Checked against ESPHome's source on 2026-11-23, which corrected ICD-002: whole numbers, speed negative toward the radar, `nan` for an empty slot, sent only on change. Coming vs going is the brain's job, from movement (owner, TBD-030 closed)._

**Done when:** dragging a kid makes both eyes follow, using placeholder gaze math.

_Still to see in real windows: [UT-002](user-tests.md#ut-002)._
_Placeholder brain (`python -m brain`): looks at the closest kid. `tests/test_step3_end_to_end.py` moves a kid through Mosquitto and checks both eyes' gaze follows (2026-11-23). Pictures and test results: [build results](results/stage-0-step-3/README.md). Still to see by eye: the four programs together at the desktop screen (`sim/README.md`)._

## Step 4 — Monster brain, first version (December)
- [x] Mood state machine: Asleep → Waking → Greeting → Watching → Goodbye (see architecture §3b), with timings from the theme settings.
- [x] Gaze: radar to house coordinates, smoothing, focus-target choice (new arrival wins, hold 3–6 s, closest breaks ties), and per-eye angle math with parallax.
- [x] Brain-owned blinks (both eyes together).
- [x] Clip pools with no-repeat shuffling and a minimum gap between lines.
- [x] Fake FPP: logs clip triggers and plays placeholder audio files through the desktop speakers. It reports "clip finished" like FPP will.
- [x] Failure behavior: radar missing → ambient mode; eye missing → keep going.
- [x] Tests for mood transitions, gaze math and clip pools.
- [ ] The owner watches a pretend visit in the real windows and tunes the values: [UT-003](user-tests.md#ut-003) ([results](results/stage-0-step-4/README.md), 2026-11-25).

_Starting values (owner, 2026-11-24), all in `themes/halloween/settings.yaml` to tune in the simulator: goodbye after 5 s with nobody, asleep after 20 quiet seconds, a comment every 10–20 s, at least 10 s between lines; focus: new arrival wins, hold 3–6 s, closest breaks ties; brain blinks every 2.5–6 s (200 ms), plus one when the eyes switch kids; door hold 15 s (TBD-028)._

**Done when:** a pretend visit plays through from asleep to goodbye and back to sleep, and it *feels* right to the owner.

## Step 5 — House preview (January)
- [x] The live eyes composited onto `docs/reference/house-front.jpg` at the two window positions (positions adjustable by dragging corners).
- [x] A simple glowing line where the lips will go (porch roof edge and railing), so the whole face reads.

- [ ] The owner decides with it: [UT-004](user-tests.md#ut-004) ([results](results/stage-0-step-5/README.md), 2026-11-26).

**Done when:** the owner can decide lopsided vs. matched eyes, eye size and colors by looking at it.

## Step 6 — Phone buttons (January)
- [x] A small web page served by the brain (reached through Tailscale, owner 2026-11-26): great costume (sparkle + compliment), burp, sing, mute voice, sleep now, wake now, and current mood.
- [ ] Lighthouse publishes it on the tailnet ([draft proposal](proposals/lighthouse-phone-page.md)), then the owner presses the buttons on the phone: [UT-005](user-tests.md#ut-005) ([results](results/stage-0-step-6/README.md), 2026-11-26).

**Done when:** pressing a button on a phone changes the monster within half a second.

## Step 7 — Content (owner, in parallel)
- [ ] Monster's name. Not decided; the house may have no name (owner, 2026-12-07, TBD-011).
- [x] Eye art direction: colors, iris style, outline weight. The sketch's look, unchanged: purple iris and lids, flat iris with a thin ring, medium outline (owner, 2026-12-07; [results](results/stage-0-step-7/README.md#2-eye-art-direction)).
- [ ] Rough voice lines recorded on a phone (yawn, 5 greetings, 5 comments, 2 goodbyes, costume compliments, burp), dropped into `themes/halloween/audio/`. Lines drafted and approved, the comment pool now 5 comments + giggle, and Piper stand-ins (lowered) for every clip, checked through the fake FPP (2026-12-11, [results](results/stage-0-step-7/README.md#3-voice-lines), [UT-007](user-tests.md#ut-007)); the owner's recordings still to come.

## Step 8 — Ready for the Pi (February)
- [x] A setup script that turns a fresh Raspberry Pi OS Lite (64-bit) install on a Pi 5 (1GB) into an eye pod: dependencies, renderer as a system service, full-screen on KMS/DRM, cursor hidden, starts at boot (`deploy/eye-pod/`, 2026-11-30; dry-run tested, no Pi yet).
- [x] A first-install checklist for the one-eye test (projector, screen, mask, shroud, mirroring, rotation): [guides/one-eye-install.md](guides/one-eye-install.md).
- [ ] The first real run on a Pi: [UT-006](user-tests.md#ut-006) (Stage 1).

**Done when:** the setup is documented well enough to run the moment the Pi arrives.

## Design reviews (in parallel with the steps above)
See [reviews/](reviews/README.md) for the entry and exit criteria.
- [ ] SRR package: concept of operations, owner's review of the subsystem requirements, verification plan, risk register.
- [ ] **SRR** (December): requirements baseline frozen (tag `srr`).
- [ ] **PDR** (late January, once Steps 2-6 run): design baseline (tag `pdr`).
- [ ] **CDR-1 (Eyes)** at Stage 0 exit (late February): go/no-go for the Stage 1 purchase.

## Exit criteria for Stage 0 (then buy Stage 1 parts)
- [ ] The owner likes the eyes in the house preview.
- [ ] Pretend visits feel right.
- [ ] Eye layout decided (lopsided or matched; rotation for each window).
- [ ] Windows measured; projector model chosen (AAXA P400 class, or the fallback).
- [ ] PDR and CDR-1 passed (see [reviews/](reviews/README.md)).
