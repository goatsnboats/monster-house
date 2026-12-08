# Stage 0, Step 7: content

> **Status:** In progress · **Date:** 2026-12-07 · **Plan:** [Step 7](../../stage-0-plan.md#step-7--content-owner-in-parallel) · **Open questions:** TBD-011 (name and voice) · **Interfaces:** [ICD-005](../../interfaces/ICD-005-theme-folder.md)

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

_After the eye art._
