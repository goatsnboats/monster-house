# TS-004 — Lip lights: what makes the mouth, and what drives it

> **Status:** Evaluating (weights set by the owner, 2026-11-30) · **Date:** 2026-11-30 · **Decides:** the lip-light controller for the LED lips (Stage 4), and whether the Hue porch bulb serves as an interim "glow mouth" before then · **TBD:** [TBD-040](../TBD.md) · **ADR:** — · **Affects:** MTH-001 to MTH-006, SYS-021, SYS-022, ICD-006, ICD-009, architecture §5 (mouth) and §3a (FPP), Stage 4, TBD-027, TBD-035, a lip simulator (SIM)

Status moves through `Framing` → `Awaiting weights` (Stop 1) → `Evaluating` →
`Recommended` (Stop 2) → `Decided (owner, YYYY-MM-DD, <where>)`.

## 1. Question

Which controller should drive the LED lips from Falcon Player's lip frames, and should the
existing Hue porch bulb act as a simple glow mouth until the lips are built?

## 2. Context

- **What depends on it:** the mouth requirements (MTH-001 to MTH-006) are written around
  WLED, so a different controller rewrites them. ICD-006 (lip frames, FPP → controller)
  and ICD-009 (network). Lip sync timing: SYS-022 (lips no more than 45 ms after or 125 ms
  before the sound) and SYS-021. The brightness cap (TBD-027) and the idle color per theme
  (TBD-035) are set in the controller. The Stage 4 purchase. The lip simulator below.
- **Owner direction:** gloss #22 (2026-11-23): "Where is WLED decided?" It came with the
  first architecture; no study chose it. Gloss #23 (2026-11-23): "We currently have a single
  porch light that is a hue bulb. Is there an interim step to have that be the mouth
  lights?" Owner approved starting this study, and asked whether it includes a simulator
  of the proposed light setup (2026-11-30): see §2.1.
- **What's fixed already:** Falcon Player plays each clip's audio and lip sequence
  together from one playlist (SHW-032); that is how the lips stay in step with the voice,
  so the controller is fed by FPP whatever is chosen. The tone: friendly, goofy, never
  scary; neighbors get a brightness cap.
- **Deadline:** before the Stage 4 purchase (CDR-4). The interim question (Part B) can be
  answered sooner, any time from Stage 3 when FPP and the voice arrive, or earlier with the
  brain alone.
- **Cost to reverse:** a controller is about $50–100 and an evening of setup, plus
  rewriting MTH-001 to MTH-003 and ICD-006. The LED strips, power supply and channels are
  the same for every option, so they don't change with this choice.

### 2.1 A lip simulator (the owner's question)

Yes. Simulator parity (CLAUDE.md) asks for one for every hardware piece, and the lips
have none yet. The house preview already draws the lips as a glowing line. The study
adds a **trial** under `trials/ts-004-lip-lights/` that animates that line from a lip
sequence: each option's look (LED lips opening and closing per segment, or the single
Hue bulb's glow brightening while the monster talks), so the owner can compare them by
watching. After the decision, the real lip simulator (in `sim/`, taking exactly the
chosen controller's input, ICD-006) is built as Stage 0/3 work, not as part of this
study.

## 3. Criteria

### Gates (must pass)

| ID | Gate | How checked | Traces to |
|---|---|---|---|
| G1 | Takes lip frames from Falcon Player over the home network, with no cloud service | Documented: FPP's output protocols and the controller's inputs | SHW-032, SYS-038, ICD-006 |
| G2 | Drives the planned LED strips (12 V addressable pixels, at least two segments: upper and lower lip) | Documented: the controller's outputs | MTH-003 |
| G3 | Runs on its own at the porch, with no PC or phone in the loop | Documented / judgment | SYS-017 |

### Weighted criteria

| ID | Criterion | Weight | How measured | 1 = | 3 = | 5 = |
|---|---|---|---|---|---|---|
| C1 | Lip sync: lips in step with the voice | **25** | Documented latency and frame rate; measured in Stage 4 | Visibly late or jumpy (over 100 ms, or under 20 frames/s) | Within SYS-022 on a good network | Well within SYS-022 with margin, steady 40+ frames/s |
| C2 | Fails friendly: a gentle idle glow when FPP is quiet or gone | **20** | Documented: does it fall back on its own | Goes dark or freezes on the last frame | Falls back, but only with extra setup or a script | Falls back on its own to a theme-colored breathe (MTH-001) |
| C3 | Owner effort: setting it up and living with it | **15** | Judgment, from the setup steps | Firmware builds, wiring and config files by hand | A web page to set up, some reading | Pre-installed, set up from a phone, plenty of how-tos |
| C4 | Simulator parity: a fake can mimic it exactly | **5** | Judgment, from its protocols | Closed or undocumented protocol | Documented, but much to fake | Small, documented input a few lines can mimic |
| C5 | Brightness cap and theme colors held in the controller | **10** | Documented | No cap; colors only from FPP | A cap, or colors, not both | Built-in brightness/current limit and presets per theme (TBD-027, TBD-035) |
| C6 | Outdoor fit: a sealed box, fusing, 12 V power | **10** | Documented | Bare board, fusing up to us | Board fits a box; fuses added by us | Made for outdoor pixel shows: fused outputs, terminal blocks |
| C7 | Cost | **15** | Documented prices, checked at scoring | Over $150 | About $75 | Under $40 |

Weights total 100. **Set by the owner, 2026-11-30, in session:** "Cost might be higher",
then option B of three offered: cost 10 → 15, simulator parity 10 → 5, the rest as
proposed.

Why the proposed weights were: lip sync (C1) is the whole point of having lips, so it leads.
Failing friendly (C2) is a project rule, and the lips glow all evening, mostly while
nobody talks. Owner effort (C3) matters because the owner isn't a full-time developer.
The rest matter, but no option is badly off on them.

## 4. Options

### Screened out

| Option | Reason |
|---|---|
| The brain drives the lips directly (ESP32 over MQTT, no FPP) | Breaks SHW-032: the lips would no longer play from the same playlist as the voice, so keeping them in step (SYS-022) becomes our problem |
| DMX lights or a DMX pixel decoder | Dominated: more parts (a DMX interface) for the same pixels, and harder to fake |
| A pixel cape on the porch Pi (FPP's own outputs) | Dominated for now: puts the pixels' power and wiring at the Pi, which also runs the brain and voice; worth a look only if the porch Pi ends up beside the lips |
| Hue bulb only, no LED lips, as the final mouth | Fails the purpose: one bulb can't make a mouth shape. Kept as Part B, an interim |

### Shortlist (Part A: the lip controller)

**A — WLED on a QuinLED Dig-Quad (today's architecture).** A small controller sold with
WLED installed. FPP streams lip frames to it over Wi-Fi (DDP). When FPP stops, WLED
shows its own effect after a short wait: a slow breathe in the theme's color. Brightness
limit and presets are built in; set up from a phone.

**B — A pixel controller FPP drives directly (e.g. a Kulp or Falcon board).** Boards made
for show lighting, configured from FPP. Sturdy, fused outputs, the usual choice for
Christmas-light shows. With nothing playing they hold the last frame or go dark; the idle
breathe would be a looping FPP sequence instead.

**C — ESPixelStick on an ESP32.** Open-source firmware for pixel shows (E1.31/DDP from
FPP), on a cheap ESP32 board. Very cheap and small. Has a basic idle setting; the
outdoor box, fusing and power are up to us.

### Part B: an interim glow mouth with the Hue porch bulb

Not scored against Part A: it answers a different question (what to do before the
lips exist). The brain, or FPP, would set the existing Hue bulb through the Hue bridge
on the home network: a slow breathe while asleep, brighter and warmer while the monster
talks, a flash for a burp. It can't lip-sync (one bulb, a few changes a second through
the bridge's normal API; Hue's streaming mode is faster but still one light). The study
will check the Hue bridge's local API and limits (documented), and show it in the lip
trial, so the owner can decide yes or no by watching.

## 5. Evidence

_Not run yet: waiting for the weights (Stop 1)._

## 6. Scores

_Not run yet._

## 7. Sensitivity

_Not run yet._

## 8. Recommendation

_Not run yet._

## 9. Decision

_Not decided._

## Links

- Gloss #22 and #23 (2026-11-23), the owner's questions.
- Architecture §5 (mouth), §3a (FPP); MTH-001 to MTH-006; ICD-006.
- TBD-027 (brightness cap), TBD-035 (idle color per theme).
