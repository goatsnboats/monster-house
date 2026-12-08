# TS-004 — Lip lights: what makes the mouth, and what drives it

> **Status:** Part A decided (owner, 2026-12-04, in session); Part B decided (owner, 2026-12-07, in session): no interim glow mouth to start · **Date:** 2026-11-30 · **Decides:** the lip-light controller for the LED lips (Stage 4), and whether the Hue porch bulb serves as an interim "glow mouth" before then · **TBD:** [TBD-040](../TBD.md) · **ADR:** [0004](../decisions/0004-lip-controller.md) (Part A, Accepted), [0005](../decisions/0005-hue-glow-mouth.md) (Part B, Accepted) · **Results:** [lip trial](results/TS-004/README.md) · **Affects:** MTH-001 to MTH-006, SYS-021, SYS-022, ICD-006, ICD-009, architecture §5 (mouth) and §3a (FPP), Stage 4, TBD-027, TBD-035, a lip simulator (SIM)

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
| A pixel cape on the porch Pi (FPP's own outputs) | Dominated: puts the pixels' power and wiring at the Pi, which also runs the brain and voice, and Pi capes need a paid FPP license from FPP 6 (ESPArtStick M4-Pi listing, checked 2026-11-30) |
| Hue bulb only, no LED lips, as the final mouth | Fails the purpose: one bulb can't make a mouth shape. Kept as Part B, an interim |

### Shortlist (Part A: the lip controller)

WLED is firmware; with cost weighted higher (owner, 2026-11-30) the board under it
matters, so option A is split in two (2026-11-30, after the first prices).

**A1 — WLED on a QuinLED Dig-Quad (today's architecture).** A small controller sold with
WLED installed, fused outputs. FPP streams lip frames to it over Wi-Fi (DDP). When FPP
stops, WLED goes back to its own effect: a slow breathe in the theme's color. Brightness
limit and presets are built in; set up from a phone.

**A2 — WLED on a Gledopto ESP32 controller.** The same WLED, on a cheap consumer board
sold with WLED installed. No fuses documented: an inline fuse and the box are ours.

**B — A show-lighting pixel controller FPP drives directly (e.g. Falcon F16V5).** Boards
made for Christmas-light shows: sturdy, fused, wired Ethernet. With nothing playing they
hold the last frame or go dark; the idle breathe would be a looping FPP sequence instead.

**C — ESPixelStick on an ESP32.** Open-source show firmware (E1.31/DDP from FPP) on a
cheap board. Very cheap; an "effect on idle" setting that forum users find unreliable;
the outdoor box, fusing and level shifting are up to us.

### Part B: an interim glow mouth with the Hue porch bulb

Not scored against Part A: it answers a different question (what to do before the
lips exist). The brain, or FPP, would set the existing Hue bulb through the Hue bridge
on the home network: a slow breathe while asleep, brighter and warmer while the monster
talks, a flash for a burp. It can't lip-sync (one bulb, a few changes a second through
the bridge's normal API; Hue's streaming mode is faster but still one light). The study
will check the Hue bridge's local API and limits (documented), and show it in the lip
trial, so the owner can decide yes or no by watching.

Three options, shown in the [lip trial](results/TS-004/README.md) (2026-12-04). Not
scored: it's a look question, which the owner decides by watching (owner, 2026-12-04:
"I want to decide by watching").

| Option | What it does | What it needs |
|---|---|---|
| **B0 — No interim** | The porch bulb stays a porch light; the mouth waits for the LED lips (Stage 4) | Nothing |
| **B1 — Steady glow** | Breathes while asleep; one bright level (90 %) while a clip plays | "A clip is playing", which the brain already has from FPP (ICD-003), and a small Hue sender |
| **B2 — Follows the voice** | Breathes while asleep; while talking, brightness follows how open the mouth is, 10 changes a second | B1's, plus each clip's loudness or lip track where the sender is (nothing has it today) |

## 5. Evidence

Checked 2026-11-30. Prices are retail listings found that day, not quotes.

| # | Finding | Tag | Source |
|---|---|---|---|
| E1 | WLED takes real-time frames (DDP, E1.31, UDP) and, when they stop, returns to its own effect after a timeout (the UDP packet carries it; 1-2 s suggested). A user confirms DDP is replaced by the default effect once packets stop | documented | [WLED UDP realtime](https://kno.wled.ge/interfaces/udp-realtime/), [WLED forum: DDP commands don't persist](https://wled.discourse.group/t/ddp-commands-dont-persist/6132) |
| E2 | WLED has no setting to hold the last frame after the stream stops: it always falls back to its effect | documented | [WLED forum: DMX/E1.31 effect control](https://wled.discourse.group/t/dmx-e1-31-effect-control/3283) |
| E3 | QuinLED Dig-Quad: about $39.50-49.99 pre-assembled, WLED installed, each output fused; QuinLED now points to the Dig-Next-2 as its cased, fused 4-output successor | documented | [QuinLED pre-assembled Dig-Quad](https://quinled.info/pre-assembled-quinled-dig-quad/), [QuinLED Dig-Quad](https://quinled.info/quinled-dig-quad) |
| E4 | Gledopto GL-C-015WL (ESP32, WLED installed, 5-24 V): about €14-16 retail; no fuse ratings documented | documented | [domadoo GL-C-015WL](https://www.domadoo.fr/lv/wifi-majas-automatizacija/9668-gledopto-gl-c-015wl-led-kontrolieris-wled-esp32-524-v-15-a-800-mikroshemas-ws2811-ws2812b-sm16703p.html), [SuperLightingLED spec](https://www.superlightingled.com/product_spec.php?products_id=6168) |
| E5 | Falcon F16V5: E1.31, Art-Net or DDP in, 16 outputs; about $280 (board), $530 ready-to-run | documented | [pixelcontroller.com F16V5](https://pixelcontroller.com/store/featured/88-f16v5.html), [store](https://pixelcontroller.com/store/2-main) |
| E6 | Show controllers fed by FPP go blank or into test mode when no data comes; FPP has to keep sending (e.g. an idle sequence) | documented | [auschristmaslighting: FPP not blanking lights](https://auschristmaslighting.com/threads/fpp-not-blanking-lights.15600) |
| E7 | ESPixelStick has an "effect on idle" timer, but forum users report it doesn't behave as expected with FPP | documented | [ESPixelStick releases](https://www.github.com/forkineye/ESPixelStick/releases), [auschristmaslighting: ESPixelStick effects](https://auschristmaslighting.com/goto/post?id=113773) |
| E8 | Hue bridge, normal API: about 10 commands a second to one light (1 a second to a group); the Entertainment API streams faster, but the lights themselves update at about 12.5 a second | documented (community sources; Signify's own pages need a developer login) | [Stack Overflow: Hue command limitation](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/22101640/philips-hue-command-limitation), [phea README](https://app.unpkg.com/phea@1.0.6/files/README.md) |
| E9 | DDP is a small, documented UDP protocol; a fake controller can read it in a few lines | documented | [DDP spec (ddp-rs)](https://docs.rs/crate/ddp-rs/latest/source/DDPSPEC.md) |
| E10 | Lip sync over Wi-Fi: no measurement yet. WLED and ESPixelStick receive over Wi-Fi; the F16V5 over wired Ethernet. SYS-022's window (45 ms late, 125 ms early) is wide next to a 25-50 ms frame | judgment; measured in Stage 4 (VE-401) |  |
| E11 | Signify's guidance, quoted from its developer pages: "roughly 10 commands per second to the /lights resource with a 100ms gap between each API call", groups 1 a second. Confirms E8's normal-API figures | documented (quoted on a forum; Signify's page needs a developer login, checked 2026-12-04) | [openHAB forum, quoting Hue System Performance](https://community.openhab.org/t/hue-lights-misbehaving/59156/9) |
| E12 | Bridge latency, from the same Signify page: 55 ms average for a brightness change, 95 ms with color, 125 ms with color and on | documented (same) | same |
| E13 | The trial's line, spoken by a computer voice (2.32 s), changes mouth shape 9.5 times a second; the shortest shape is 30 ms. LED lips at 50 ms frames show 21 of the 22 shapes; 13 are shorter than the Hue's 100 ms between commands, and one bulb can't show a shape anyway, only how open the mouth is | measured (trial model, shapes hand-timed to the voice) | [lip trial](results/TS-004/README.md), `results.json` |
| E14 | The four looks on the house preview, as clips with the voice (natural and lowered) to watch on a phone | measured (trial) | [lip trial clips](results/TS-004/README.md#the-clips) |
| E15 | The porch sconce is purple in the photo: the Hue bulb is a color bulb | judgment (from the photo) | `docs/reference/house-front.jpg` |

## 6. Scores

Part A. Weights as set by the owner. Each score cites its evidence (§5).

| Criterion (weight) | A1 WLED, QuinLED | A2 WLED, Gledopto | B Falcon F16V5 | C ESPixelStick |
|---|---|---|---|---|
| C1 Lip sync (25) | 4 (E10: Wi-Fi) | 4 (E10) | 5 (E10: wired) | 4 (E10) |
| C2 Fails friendly (20) | 5 (E1, E2) | 5 (E1, E2) | 2 (E6) | 3 (E7) |
| C3 Owner effort (15) | 5 (E3: pre-flashed, phone setup) | 5 (E4: pre-flashed) | 3 (E5: show-grade setup) | 2 (flash firmware, wire a level shifter) |
| C4 Simulator parity (5) | 5 (E9) | 5 (E9) | 5 (E9) | 5 (E9) |
| C5 Brightness cap, theme colors (10) | 5 (WLED's current limiter and presets) | 5 (same) | 3 (brightness, no presets) | 3 (brightness, basic effects) |
| C6 Outdoor fit (10) | 4 (E3: fused; box ours) | 3 (E4: fuse and box ours) | 5 (E5) | 2 (bare board) |
| C7 Cost (15) | 4 (E3: ~$45) | 5 (E4: ~€16) | 1 (E5: $280+) | 5 (~$15 board) |
| **Weighted total (of 500)** | **450** | **455** | **330** | **340** |

## 7. Sensitivity

- **A1 vs A2 is a tie in all but name (450 vs 455).** It flips if outdoor fit gains 5
  points from cost, or if the Gledopto's lack of fuses costs it one more point. What it
  really hinges on: paying about $30 more for fused outputs on a board made for this,
  versus the cheapest board plus an inline fuse.
- **WLED vs the rest is not close.** B beats A2 only on lip sync (by one point) and outdoor
  fit (by two): to tie on one weight, lip sync would need 125 more points, or outdoor fit
  63 more. C beats A2 on nothing, so no single weight can make it tie.
- **Other weightings** (the owner asked, 2026-12-04). The same scores under the weights
  first proposed and the three offered at Stop 1:

  | Weights | A1 QuinLED | A2 Gledopto | B Falcon | C ESPixelStick |
  |---|---|---|---|---|
  | First proposal (cost 10) | 455 | 455 | 350 | 340 |
  | A (cost 20) | 450 | 465 | 310 | 355 |
  | **B (cost 15, chosen)** | 450 | 455 | 330 | 340 |
  | C (cost 25) | 450 | 470 | 290 | 360 |

  WLED leads under every one; only the board moves, toward the Gledopto as cost counts
  more.
- **Gates:** all four pass. A2 and C pass G2 (two lip segments) through WLED or firmware
  segments on one output if the board has only one.

## 8. Recommendation

**Part A (provisional): keep WLED**, as the architecture has it. It wins clearly on
failing friendly (its own idle breathe when FPP stops, MTH-001) and on owner effort,
and loses little on lip sync. **The board is a close call for the owner:** the QuinLED
(fused, made for this, about $45) or a Gledopto (about €16, fuse it ourselves).
Claude leans to the QuinLED for a board that sits outdoors all season, but the scores
don't separate them.

Main risk: lip sync over the porch Wi-Fi (E10), the same for both. What would change
it: a Stage 4 measurement outside SYS-022, which would favor wired Ethernet (option B, or
WLED on a board with Ethernet). Cost to reverse: one controller and an evening; the
strips and power stay.

**Part B: the owner decides by watching** the [lip trial's clips](results/TS-004/README.md#the-clips)
(E14). What the trial shows:

- One bulb can't make a mouth shape, and 10 changes a second can't follow them (E11, E13):
  the most a glow mouth can say is "the monster is talking now" (B1) or a pulse per
  syllable or so (B2). The LED lips show every shape.
- The bulb costs nothing (owned) and the bridge's local API needs no cloud (E8).

**If the owner wants an interim at all, Claude leans to B1 (steady)** (judgment): it needs
only what the brain already knows (a clip is playing, ICD-003), so it is a few lines in a
small sender, and it is thrown away cheaply at Stage 4. B2's extra liveliness needs each
clip's loudness or lip track fed to the sender, work that the LED lips make redundant a
stage later. **Whether either beats B0 (no interim) is the look question**: does the glow
read as the monster talking, with the eyes, from the street? Claude can't judge that; the
clips have the voice since 2026-12-04 (a computer stand-in), so the owner can.

Main risks (judgment): the porch light is also the household's porch light, so Hue app
schedules or other automations would fight the sender during show hours; if the sender
stops, the bulb stays where it was last set (not a breathe), so the sender must leave it
as a plain porch light when it stops or the show ends; brightness near neighbors
(TBD-027). What would change it: hearing the voice with the glow (Stage 3), or the owner
finding the glow reads as a flickering porch light. Cost to reverse: none for B0; for B1
or B2, removing a small sender and its topic.

**Couplings** (if B1 or B2): a new message (brain → glow mouth) in `shared/` and an ICD,
which is a message-format change for the owner to approve; a component and requirements
for the sender (Stage 3, retired or kept as an accent at Stage 4); a simulator (the
house preview can be it, like this trial); a Hue bridge app key, a secret kept out of the
repo; and, for B2, a per-clip loudness or lip track the brain or sender can read.

## 9. Decision

**Part A: A1, WLED on a QuinLED board** ([ADR 0004](../decisions/0004-lip-controller.md)).
Decided by the owner on 2026-12-04, in session: "I think I like a1 with the outdoor
board", choosing the fused, outdoor-made board over the Gledopto, which scored 5 points
higher at the owner's weights. The scores alone didn't separate them (§7).

**Part B: B0, no interim glow mouth to start** ([ADR 0005](../decisions/0005-hue-glow-mouth.md)).
Decided by the owner on 2026-12-07, in session, after watching the lip trial's clips
([results](results/TS-004/README.md)): "B0 to start (maybe add more complexities later)".
Claude had leaned to B1 (steady glow) if there was to be an interim at all; B1 and B2
stay possible later, as a new decision (§8 lists what each needs). Part B was not
scored: a look question, decided by watching (§4).

## Links

- Gloss #22 and #23 (2026-11-23), the owner's questions.
- [Lip trial results](results/TS-004/README.md) (Part B), trial code in `trials/ts-004-lip-lights/`.
- Architecture §5 (mouth), §3a (FPP); MTH-001 to MTH-006; ICD-006.
- TBD-027 (brightness cap), TBD-035 (idle color per theme).
