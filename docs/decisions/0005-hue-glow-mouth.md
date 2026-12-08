# 0005 — No interim glow mouth: the Hue porch bulb stays a porch light, for now

> **Status:** Accepted (owner, 2026-12-07, in session) · **Date:** 2026-12-07 · **Deciders:** owner · **Supersedes:** — · **Trade study:** [TS-004](../trades/TS-004-lip-lights.md) (Part B)

## Context

The LED lips arrive at Stage 4 (ADR 0004). Before then the house has eyes and, from
Stage 3, a voice, but no mouth. The owner asked (gloss #23) whether the existing Hue
porch bulb could be the mouth in the meantime. A Hue bridge takes about 10 commands a
second to one light, with about 55 ms latency (TS-004 E8, E11, E12), and one bulb can't
make a mouth shape. The lip trial ([results](../trades/results/TS-004/README.md)) showed
the same line, with a computer voice, as LED lips and as two styles of Hue glow, so the
owner could decide by watching. Claude had leaned to a steady glow (B1) if the owner
wanted an interim at all.

## Decision

**No interim glow mouth to start (TS-004 option B0).** The Hue porch bulb stays the
household's porch light; the monster has no mouth until the LED lips are installed
(Stage 4). The owner, 2026-12-07: "B0 to start (maybe add more complexities later)".

## Consequences

- Nothing to build: no new message, component, requirement, simulator or Hue bridge key.
  MTH-001 to MTH-006 and ICD-006 stand as written.
- From Stage 3 the voice plays with no light moving on the porch.
- The door stays open: a steady glow (B1) or a glow that follows the voice (B2) can be
  added later as a new decision that supersedes this one. TS-004 §8 lists what each would
  need (a brain → glow-mouth message, a small Hue sender, a bridge key kept out of the
  repo, no Hue schedules on the porch light during show hours; for B2, each clip's
  loudness or lip track). The trial code in `trials/ts-004-lip-lights/` shows both looks.

## Alternatives considered

- **B1, steady glow:** breathes while asleep, one bright level while a clip plays; needs
  only "a clip is playing" from FPP (ICD-003). Claude's lean; not chosen to start, kept as
  a later addition.
- **B2, the glow follows the voice:** livelier (a pulse per syllable or so, 10 changes a
  second), but needs each clip's loudness or lip track fed to the sender, work the LED
  lips replace a stage later.

## Links

- [TS-004](../trades/TS-004-lip-lights.md) §4 (Part B), §5 (E8, E11–E15), §8, §9.
- [Lip trial results](../trades/results/TS-004/README.md), trial code `trials/ts-004-lip-lights/`.
- Gloss #23 (2026-11-23), the owner's question. Decided by the owner on 2026-12-07, in session.
