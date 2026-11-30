# First install: the one-eye test

> **Status:** Draft, for Stage 1 (written before any Pi or projector is owned) · **Updated:** 2026-11-30 · **Plan:** [Stage 0 Step 8](../stage-0-plan.md#step-8--ready-for-the-pi-february) · **User test:** [UT-006](../user-tests.md#ut-006) · **Requirements:** EYE-012, EYE-013, ICD-011, ICD-013

A checklist for putting one eye in one window for the first time: the Pi, the projector,
the screen, the mask and the shroud, then mirroring and rotation. Start with the **small
left window**: if the eye reads there, it reads anywhere. Tick each box; write down what
you measured next to it, since those numbers go back into `config/site.yaml`.

## Before the evening

- [ ] **Pi set up on the desk first,** with a monitor or the projector on the desk
  (`deploy/eye-pod/README.md` in the repository):
  flash, `install.sh`, and see the eye full screen at boot. Don't debug software in the
  bedroom.
- [ ] **The broker is reachable from the Pi.** In Stages 1-2 the brain and Mosquitto run
  on the desktop, which today listens only on itself (127.0.0.1). Opening it to the eye
  pods needs a lighthouse proposal first (see the README). For the very first test, skip
  it: the eye wanders and blinks on its own without the brain.
- [ ] **Window measured:** the usable glass, width × height (left: 27 × 48 in, measured
  2026-11-15). The glass size is already in `config/site.yaml` (`window_m`).
- [ ] **The eye layout is chosen** (UT-004): fills the window, ovals, or matched. It decides
  the mask below.

## Parts and tools

- [ ] Pi 5 (1GB) with its power supply, the SD card (set up above) and a micro-HDMI to
  HDMI cable.
- [ ] Short-throw projector (the AAXA P400 class is discontinued; whatever replaced it in
  the purchase) on a small stand or shelf. Throw: about 0.7 × the image's long side
  (a 48-in tall image needs about 34 in behind the screen; measure the room first).
- [ ] Rear-projection screen material cut to the glass, and a way to hang it on the inside
  of the window, facing out.
- [ ] Black mask fabric (see "Mask" below).
- [ ] Shroud: blackout fabric and a light frame (PVC or 1×2) from the projector to the
  window frame.
- [ ] Power strip, tape, clamps, a tape measure, a phone to take photos from the street.

## Setting up (in the bedroom)

1. **Screen.** Hang the screen on the inside of the glass, smooth and tight. The bright
   side faces the street.
2. **Projector.** Place it behind the screen at the throw distance, lens centered on the
   glass. Turn on the projector's own keystone correction only if the image can't be
   squared by moving it.
3. **Pi.** HDMI to the projector, then power. In about half a minute the eye appears full
   screen, with no text and no cursor (EYE-012).
4. **Rotation.** If the projector lies on its side to fill a tall window, set
   `rotate_deg: 90` for this eye in `config/site.yaml` (TBD-005), copy it over with
   `install.sh` again, and check the eye is upright from the street.
5. **Mirroring.** From the street, the eye must look toward a person on the sidewalk, not
   away. Rear projection flips left and right, so `mirror: true` is the default. Check it:
   walk across the sidewalk; the iris should follow you, not move the other way.
6. **Fit.** The eye should fill the glass edge to edge. Move the projector or zoom until
   it does, then lock the stand.
7. **Mask.** With "fills the window" (square), the whole glass is the eye: the mask is
   just a black border hiding any spill onto the frame. With ovals, the mask is black
   fabric with an eye-shaped hole over the screen, so the projector's not-quite-black
   never shows as a gray rectangle.
8. **Shroud.** Close the gap from the projector to the window frame, so no light spills
   into the room and the eye looks clean from outside.

## Checking it from the street

- [ ] The eye reads from the sidewalk and from the street, at dusk and in full dark.
- [ ] Brightness matches the house: not glaring (set `brightness` per eye).
- [ ] The window's grilles across the eye look right (the house preview showed them, Step 5).
- [ ] Blinks look smooth; nothing tears or stutters (60 fps, UT-001's question, now on the Pi).
- [ ] Unplug the network: the eye keeps wandering and blinking on its own (EYE-006).
- [ ] Pull the Pi's power and plug it back in: the eye comes back by itself, with no text
  on the screen.
- [ ] Photos from the street, for the results page.

## Afterwards

Write down the throw distance, projector settings, brightness, rotation and mirroring in
`config/site.yaml` and in UT-006's result. Those are the numbers the second eye reuses.
