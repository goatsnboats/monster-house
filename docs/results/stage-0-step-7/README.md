# Stage 0, Step 7: content

> **Status:** Name open (TBD-011); eye art decided; voice lines drafted, stand-ins in, recordings to come · **Date:** 2026-12-07 to 2026-12-11 · **Plan:** [Step 7](../../stage-0-plan.md#step-7--content-owner-in-parallel) · **Open questions:** TBD-011 (name and voice) · **Interfaces:** [ICD-005](../../interfaces/ICD-005-theme-folder.md)

**Done when:** the monster has a name, an eye art direction, and rough voice lines for
every clip in the Halloween theme's pools in `themes/halloween/audio/`.

The owner decides all three; this page records what was offered and what was chosen.

## 1. Name

**Not decided (owner, 2026-12-07): "Not sure yet, I might not name the house."** TBD-011
stays open, and "no name" is a real option, so every voice line is written to work
without a name.

Offered, in case a name comes later:

| Flavor | Names |
|---|---|
| House puns | Doorothy, Shingles, Gutterbug, Sir Porchington, Atticus, Winnie (the windows) |
| Goofy old-fashioned | Mortimer ("Morty"), Bartholomew ("Barty"), Hubert, Murgatroyd, Percival, Mabel |
| Big soft lug | Gus, Lumpy, Moe, Bumble, Gordo |
| Silly sounds | Boogaloo, Snorkel, Wumpus, Fuzzbucket, Mumbles, Bonk |

## 2. Eye art direction

Options side by side, for the owner to choose (UT-004 asks the same about the iris color
and the lids' purple). Every picture is the real eye renderer: a close-up of one eye
(looking, then happy, which shows the lids), and both windows on the house at the
preview's darkest dusk in today's layout (each eye fills its window). Options the theme
can't set yet (lid and ring colors, iris style, outline weight) were tried on a patched
copy of the shader for that picture only. Made with
`.venv/bin/python -m tools.results.stage_0_step_7 --software`.

**Iris colors, with the sketch's purple lids and ring (today):**

![Iris colors with purple lids](figures/01-iris-colors.png)

**Iris colors, with the lids and ring a darker shade of the iris:**

![Iris colors with matched lids](figures/02-iris-colors-matched.png)

**Iris styles:**

![Iris styles](figures/03-iris-styles.png)

The same, larger:

![Iris styles, close up](figures/03b-iris-styles-large.png)

**Outline weight** (around the white and on the lid edges):

![Outline weights](figures/04-outline-weight.png)

From the street, at the house picture's size, the iris style hardly shows; the color and
the outline do.

**Chosen (owner, 2026-12-07): the sketch's look, unchanged.**

| | Choice |
|---|---|
| Iris color | Purple `#7a55e0` (today's; `themes/halloween/settings.yaml`) |
| Lids and iris ring | The sketch's fixed purples (`#4b2f86`, `#3b2a7a`), not tinted from the iris |
| Iris style | A: flat with a thin ring |
| Outline weight | Medium, as sketched |

Nothing in the renderer or the theme changes. This answers UT-004's iris-color and lid
questions; its layout and size questions stay open there.

## 3. Voice lines

**Lines: the first draft, approved as a first draft (owner, 2026-12-07)**, to change
after hearing them out loud. The script is `themes/halloween/lines.yaml`: no component
reads it; `tools/voice` makes stand-ins from it and checks that every clip in the pools
has a line. No line uses a name (TBD-011).

**Comment pool: 5 comments and the giggle (owner, 2026-12-07).** `comment_04` and
`comment_05` were added to `themes/halloween/settings.yaml`; the owner picked their words
from four.

**Stand-ins: Piper, lowered (owner, 2026-12-07).** Until the owner's phone recordings
arrive, every clip is local-llm's Piper text-to-speech (127.0.0.1:10200, its default
voice, no voice named so nothing was downloaded), lowered about 4 semitones like TS-004's
trial. The yawn, giggle, burp and snore are spoken approximations (the `say:` text in
`lines.yaml`), not real sounds. `themes/halloween/audio/sources.yaml` records where each
clip came from; a stand-in never replaces the owner's recording.

**Audio format (a technical call, within ICD-005's "48 kHz, the same loudness"):** WAV,
48 kHz, mono, 16-bit, silence trimmed from both ends, -18 LUFS integrated with peaks under
-1.5 dBTP (ffmpeg's two-pass `loudnorm`, one steady gain per clip). -16 LUFS left the two
peakiest short clips 1.5 LU quiet, because the peak limit stopped them; at -18 every
clip lands within 0.1 LU. How loud the show is stays with FPP's volume cap and the amp
(TBD-026).

**The fake FPP plays each clip for its length.** `tools/results/stage_0_step_7_voice.py`
times every clip two ways: on a pretend clock (within 10 ms of the WAV, all 18), and live,
with `sim.fake_fpp` running as its own program and each start sent over MQTT the way the
brain sends it, timed from the start to "idle" (50-100 ms longer than the WAV: the fake
FPP's 50 ms loop plus the MQTT round trips; all within 0.15 s). Numbers in
<a href="results/stage-0-step-7/clip-lengths.json">clip-lengths.json</a>. The players below are
64 kb/s MP3 copies for the docs site; the show plays the WAVs.

| Clip | Pool | Line (to record) | Stand-in | Length (s) | Fake FPP, live (s) |
|---|---|---|---|---|---|
| `yawn_01` | wake | [big yawn] ...Mmm? Oh! Somebody's here! | <audio controls preload="none" src="results/stage-0-step-7/audio/yawn_01.mp3"></audio> | 2.75 | 2.81 |
| `greet_01` | greet | Oh! Hello there! Happy Halloween! | <audio controls preload="none" src="results/stage-0-step-7/audio/greet_01.mp3"></audio> | 2.01 | 2.11 |
| `greet_02` | greet | Visitors! Hooray! Come on up! | <audio controls preload="none" src="results/stage-0-step-7/audio/greet_02.mp3"></audio> | 2.23 | 2.31 |
| `greet_03` | greet | Well, hi! I was hoping somebody would come by! | <audio controls preload="none" src="results/stage-0-step-7/audio/greet_03.mp3"></audio> | 2.54 | 2.61 |
| `greet_04` | greet | Ooh, trick-or-treaters! My favorite! | <audio controls preload="none" src="results/stage-0-step-7/audio/greet_04.mp3"></audio> | 2.27 | 2.36 |
| `greet_05` | greet | Hey there! Don't mind me, I'm just a house. | <audio controls preload="none" src="results/stage-0-step-7/audio/greet_05.mp3"></audio> | 2.31 | 2.41 |
| `comment_01` | comment | Psst... the candy's by the door! | <audio controls preload="none" src="results/stage-0-step-7/audio/comment_01.mp3"></audio> | 1.43 | 1.51 |
| `comment_02` | comment | I'd give you the candy myself, but I don't have any hands! | <audio controls preload="none" src="results/stage-0-step-7/audio/comment_02.mp3"></audio> | 2.97 | 3.06 |
| `comment_03` | comment | Have you ever seen a house wink? ...Me neither. | <audio controls preload="none" src="results/stage-0-step-7/audio/comment_03.mp3"></audio> | 2.35 | 2.41 |
| `comment_04` | comment | That's a big candy bag! You must be a pro! | <audio controls preload="none" src="results/stage-0-step-7/audio/comment_04.mp3"></audio> | 2.56 | 2.61 |
| `comment_05` | comment | Shh... I'm actually a very good hide-and-seek player. | <audio controls preload="none" src="results/stage-0-step-7/audio/comment_05.mp3"></audio> | 3.39 | 3.46 |
| `giggle_01` | comment | [happy giggle] Hee hee hee! | <audio controls preload="none" src="results/stage-0-step-7/audio/giggle_01.mp3"></audio> | 0.96 | 1.05 |
| `bye_01` | bye | Bye-bye! Happy Halloween! | <audio controls preload="none" src="results/stage-0-step-7/audio/bye_01.mp3"></audio> | 1.72 | 1.81 |
| `bye_02` | bye | See you later! Don't eat all your candy at once! | <audio controls preload="none" src="results/stage-0-step-7/audio/bye_02.mp3"></audio> | 2.68 | 2.76 |
| `costume_01` | costume | Whoa! What a fantastic costume! | <audio controls preload="none" src="results/stage-0-step-7/audio/costume_01.mp3"></audio> | 2.29 | 2.36 |
| `costume_02` | costume | Ooh, I LOVE your costume! So spooky... in a good way! | <audio controls preload="none" src="results/stage-0-step-7/audio/costume_02.mp3"></audio> | 2.88 | 2.96 |
| `burp_01` | burp | [burp] ...Oops! Excuse me! Too much candy. | <audio controls preload="none" src="results/stage-0-step-7/audio/burp_01.mp3"></audio> | 3.19 | 3.26 |
| `snore` | snore | [slow snore... snore... little whistle] (about 3 s) | <audio controls preload="none" src="results/stage-0-step-7/audio/snore.mp3"></audio> | 4.61 | 4.67 |

Run it again with:

```bash
.venv/bin/python -m tools.voice check                          # every clip: line, file, format, loudness
.venv/bin/python -m tools.results.stage_0_step_7_voice --live  # clip lengths through the fake FPP (no show running)
```

**Hear them in a show:** `bin/monster --sound` ([UT-007](../../user-tests.md#ut-007)).

**Next: the owner's recordings (owner, 2026-12-11: record later).** The stand-ins carry
the show until then. When they're recorded: the owner sends the phone's files as they
are named and says which clip each one is; they're converted one by one with
`.venv/bin/python -m tools.voice convert FILE --clip NAME`, replacing the stand-ins (the
recordings are then marked in `sources.yaml` and never overwritten), and
`tools.voice check` plus the live clip-length check run again. How the files reach this
machine is still open: the owner copying them into a drop folder, or Taildrop (needs one
`sudo` command from `gandriano`, and may not work on a tagged machine, lighthouse 020).
