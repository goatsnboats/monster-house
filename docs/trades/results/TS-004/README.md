# TS-004 results report — the lip trial: LED lips or a Hue glow mouth

> **Status:** Final (trial run 2026-12-04); the owner chose B0, no interim, on 2026-12-07 · **Date:** 2026-12-04 · **Study:** [TS-004](../../TS-004-lip-lights.md) (Part B, §2.1) · **Decision:** [ADR 0005](../../../decisions/0005-hue-glow-mouth.md) (Accepted 2026-12-07: no interim glow mouth to start) · **TBD:** [TBD-040](../../../TBD.md)

> **🔊 The MP4 clips have sound** (added 2026-12-04): the line is spoken by a
> computer voice (local-llm's Piper service, its default voice), in two versions:
> natural, and about 4 semitones lower. Turn your phone's sound on. The GIFs are silent
> previews. The voice is a stand-in: the monster's real voice isn't chosen yet (TBD-011).
> The players and file links are written for the docs site; on GitHub they won't play.

This report backs up TS-004 Part B: should the Hue porch bulb be an interim "glow mouth"
until the LED lips exist (Stage 4)? It is a look question, so the evidence is mostly
clips to watch. Everything here can be regenerated from
[`trials/ts-004-lip-lights/`](../../../../trials/ts-004-lip-lights/README.md) (see
[Reproduce](#reproduce)).

## Summary

The same voice line, "Hi there! Ooh, I love your costume!", played on the house preview
in four looks over the same 11 seconds: asleep (0–3 s), waking (3–4 s), the line
(4–6.3 s), listening (6.3–11 s).

**What to watch for (the owner's call):**
1. Do the **LED lips** read as a talking mouth from the street? Straight or curved?
2. Does the **Hue glow** read as the monster talking, or only as a porch light pulsing?
   "Follows the voice" or "steady while talking"?
3. Is a Hue glow mouth worth having **until Stage 4**, next to the eyes?

**What the trial found:**
- **The LED lips show nearly every mouth shape in the line** (measured, in the model):
  the voice changes shape 9.5 times a second; at one lip frame every 50 ms, 21 of the 22
  shapes appear, and the one missed is a 30 ms in-between shape, as in any 50 ms sequence.
- **The Hue bulb can't show mouth shapes at all**, only how open the mouth is, and only
  10 changes a second: 13 of the line's 22 shapes are over before the next command could
  be sent (measured, in the model). What it can show is a pulse per syllable or two
  (follow) or "it's talking now" (steady).
- **What each Hue style needs** (judgment): *steady* needs only "a clip is playing", which
  the brain already gets from FPP (ICD-003). *Follow* needs the line's loudness or lip
  track wherever the bulb is driven from, which nothing has today.

## The clips

Each clip is 11 s, 30 frames a second. The voice starts at 4 s, when FPP would start the
clip. Each comes with the natural voice and the lower voice; the player on this page
plays the natural one, and the links open either. The label at the bottom-left of
each panel says what the lips or bulb are doing; the bar at the bottom shows the scene.

### 1. LED lips, straight and curved

<video controls playsinline preload="metadata" src="trades/results/TS-004/clips/01-led-lips.mp4" width="100%"></video>

With sound: <a href="trades/results/TS-004/clips/01-led-lips.mp4">natural voice</a> · <a href="trades/results/TS-004/clips/01-led-lips-lower.mp4">lower voice</a> (MP4, under 1 MB). Silent preview:

![LED lips: straight (left), curved smile (right)](clips/01-led-lips.gif)

- **Asleep:** both whole lips breathe slowly in the theme purple: WLED's own effect, since
  FPP isn't streaming (MTH-001).
- **Talking:** the lips switch to FPP's frames: each mouth shape from architecture §5 in
  turn, one frame every 50 ms. Watch "Ooh" (short bright center, at about 4.9 s) against
  "Hi" and "I" (both lips full width).
- **After the line:** the lips hold the closed `rest` shape (center third, dim) for
  WLED's 2 s timeout, then go back to breathing at about 8.3 s.
- **Curved:** Step 5's "both lips curved" mouth. The shapes are the same; only the strips
  bend.

### 2. Hue glow mouth, two styles

<video controls playsinline preload="metadata" src="trades/results/TS-004/clips/02-hue-glow.mp4" width="100%"></video>

With sound: <a href="trades/results/TS-004/clips/02-hue-glow.mp4">natural voice</a> · <a href="trades/results/TS-004/clips/02-hue-glow-lower.mp4">lower voice</a> (MP4, under 1 MB). Silent preview:

![Hue glow: follows the voice (left), steady while talking (right)](clips/02-hue-glow.gif)

No LED lips: only the porch sconce right of the door, which is the Hue bulb.
- **Asleep:** the bulb breathes, 10–35 % (judgment).
- **Follows the voice:** while talking, 45–100 %, rising quickly on open shapes (AI, O)
  and falling more slowly, sent as one command every 0.1 s, each reaching the bulb 60 ms
  later and fading over 100 ms.
- **Steady while talking:** one command to 90 % when the line starts, back to breathing
  when it ends.

### 3. All four together

<video controls playsinline preload="metadata" src="trades/results/TS-004/clips/03-all-four.mp4" width="100%"></video>

With sound: <a href="trades/results/TS-004/clips/03-all-four.mp4">natural voice</a> · <a href="trades/results/TS-004/clips/03-all-four-lower.mp4">lower voice</a> (MP4, under 1 MB). Silent preview:

![All four looks](clips/03-all-four.gif)

### The mouth shapes

Every shape in the trial's table, on the straight lips (top two rows) and the curved
lips (bottom two). `rest`, `MBP`, `E`, `AI` and `O` are architecture §5's; `U`, `WQ`,
`FV`, `L` and `etc` are Claude's guesses for the table's "in-between variations".

![The ten mouth shapes, straight and curved](figures/01-mouth-shapes.png)

## Method

- **The voice:** the line spoken by Piper 2.5.4, local-llm's text-to-speech service on
  this machine (`127.0.0.1:10200`, documented for local clients in local-llm's
  `docs/clients.md`), in its default voice; nothing was downloaded or changed there. The
  lower copy is pitched down by a factor of 0.8 (about 4 semitones) and sped back up, so
  it has the same timing (ffmpeg `asetrate`, `atempo`). Files: <a href="trades/results/TS-004/audio/line-natural.wav">natural</a>, <a href="trades/results/TS-004/audio/line-lower.wav">lower</a> (WAV).
- **The lip track: a timed list of mouth shapes, not a clip's loudness.** There are no
  recordings of the monster yet (Step 7). The real lips will be driven by xLights, which breaks a
  line into mouth shapes from its text (Preston Blair set) and exports one frame every
  50 ms; a list of the same shapes, timed by hand to the computer voice's loudness (the words
and pauses are easy to see in it), is the nearest stand-in. A loudness curve
  couldn't tell O from E, so it couldn't show the mouth-shape table. The Hue look uses
  the same list, reduced to one number per shape (how open the mouth is), smoothed like a
  loudness meter.
- **LED lips:** each lip is a line of brightness along the strip (48 samples; the
  diffuser blurs the 60 LEDs/m), drawn on the house preview's lip line
  (`sim/house_preview.yaml`). FPP's frames while the line plays; WLED's breathe
  otherwise, after a 2 s timeout (E1: 1–2 s suggested).
- **The Hue bulb:** the brightness wanted is sampled every 0.1 s (10 commands a second,
  E8/E11); each command arrives 60 ms later (E12: 55 ms average for a brightness change)
  and fades over 100 ms (the smallest non-zero transition, judgment from the API's
  1/10 s units). The color stays the theme purple; the photo shows the bulb is already
  purple, so it's a color bulb (judgment, from the photo). Its brightness darkens or
  brightens the photo's porch around the sconce, plus a glow on the bulb.
- **The eyes:** the real eye renderer, asleep, then `sleepy` and `happy`, looking at a
  kid on the walk; two blinks. Dusk level 0.55, as in Step 5's figures.
- **Machine:** the owner's desktop, Ubuntu 26.04.1, drawn offscreen with Mesa's software
  renderer (llvmpipe; the GPU wasn't reachable from the session's sandbox), 32 s for all
  three clips. Speed doesn't matter here: the clips are rendered frame by frame at 30 fps.

## Evidence

Tagged as in the study. E1–E10 are the study's; E11–E15 are new.

| # | Finding | Tag | Source |
|---|---|---|---|
| E11 | Signify's guidance, quoted from its developer pages: "stay at roughly 10 commands per second to the /lights resource with a 100ms gap between each API call. For /groups commands you should keep to a maximum of 1 per second" | documented (Signify's text, quoted on a community forum; Signify's own page needs a developer login, checked 2026-12-04) | [openHAB forum, 2018-12-09, quoting Hue System Performance](https://community.openhab.org/t/hue-lights-misbehaving/59156/9) |
| E12 | Average latency through the bridge: 55 ms for a brightness change, 95 ms for brightness and color, 125 ms for brightness, color and on | documented (same quoted block, from the same Signify page) | same |
| E13 | The line (Piper, 2.32 s) changes mouth shape 9.5 times a second (22 shapes); the shortest lasts 30 ms, the median 70 ms. LED lips at one frame every 50 ms show 21 of the 22 (a 30 ms `etc` falls between frames); 13 are shorter than the Hue's 100 ms between commands. (First run, with a slower hand-timed line of 3.2 s: 7.2 a second, all 23 shown, 6 shorter than 100 ms) | measured (trial model; shapes hand-timed to a computer voice) | <a href="trades/results/TS-004/results.json">results.json</a> |
| E14 | The Hue "follow" style sends 32 commands during the line, 45–100 %; "steady" sends the same 32 at 90 % (the model re-sends every 0.1 s; a real sender would send one) | measured (trial model) | <a href="trades/results/TS-004/logs/hue-follow-commands.csv">follow log</a>, <a href="trades/results/TS-004/logs/hue-steady-commands.csv">steady log</a> |
| E15 | The porch sconce is purple in the photo, so the Hue bulb is a color bulb | judgment (from `docs/reference/house-front.jpg`) | |

## Limitations

- **A picture, not the porch.** The glow is painted on a photo: a real bulb in its
  fixture, from the street, may look brighter or dimmer, and its light on the porch
  ceiling and floor isn't modelled. The LED lips are the layout's guessed positions.
- **A computer voice, not the monster's.** The voice is Piper's default narrator, natural
  or lowered; the real voice (TBD-011) will be livelier and its lines longer. The mouth
  shapes were timed to it by hand, not by xLights. The live window is still silent.
- **No bridge was used.** The rate and latency are Signify's published figures (E11,
  E12) in a model, not measured on the owner's bridge. The bridge's busier with other
  apps and automations sending to it.
- **The mouth shapes are guesses** beyond architecture §5's five; they get tuned in
  xLights at Stage 4 anyway.
- **The faster Entertainment API** (E8: lights update about 12.5 times a second) wasn't
  modelled: 25 % faster wouldn't let one bulb show mouth shapes, and it needs a
  streaming client and an entertainment area set up in the Hue app (judgment).

## Reproduce

From the repository root:

```bash
.venv/bin/python trials/ts-004-lip-lights/voice.py                    # the voice line from local-llm's Piper (needs it running)
.venv/bin/python trials/ts-004-lip-lights/trial.py clips              # GPU; or add --software
.venv/bin/python trials/ts-004-lip-lights/trial.py live               # a window: v next look, Space replay, Esc quit
.venv/bin/python -m pytest trials/ts-004-lip-lights                   # the trial's 7 tests
```

`voice.py` writes `audio/`; `clips` writes `clips/`, `figures/`, `logs/` and `results.json`
here. Both need `ffmpeg`. If the mouth-shape timings change, `lip_track.py` has them.

## Figure index

| File | What |
|---|---|
| `clips/01-led-lips.mp4`, `-lower.mp4`, `.gif` | LED lips, straight and curved (natural voice, lower voice, silent preview) |
| `clips/02-hue-glow.mp4`, `-lower.mp4`, `.gif` | Hue glow, follows the voice and steady |
| `clips/03-all-four.mp4`, `-lower.mp4`, `.gif` | All four |
| `audio/line-natural.wav`, `line-lower.wav`, `voice.json` | The voice line, and how it was made |
| `figures/01-mouth-shapes.png` | The ten mouth shapes, straight and curved |
| `figures/0N-*-still.png` | One frame of each clip at 5.9 s (mid-line) |
| `logs/hue-*-commands.csv` | Every command the Hue model sends: when, when it arrives, from and to |
| `results.json` | The run's numbers |

## Sources

- [openHAB forum: Hue lights misbehaving, post 9](https://community.openhab.org/t/hue-lights-misbehaving/59156/9) (2018-12-09, quoting Signify's [Hue System Performance](https://developers.meethue.com/develop/application-design-guidance/hue-system-performance/), login required), checked 2026-12-04.
- local-llm's `docs/clients.md` (its speech services, for clients on this machine), read 2026-12-04.
- TS-004 §5, E1 (WLED's timeout) and E8 (the Hue rates first found).
