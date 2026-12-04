# 0005 — The Hue porch bulb is a steady glow mouth until the LED lips exist

> **Status:** Proposed · **Date:** 2026-12-04 · **Deciders:** owner · **Supersedes:** — · **Trade study:** [TS-004](../trades/TS-004-lip-lights.md) (Part B)

## Context

The LED lips arrive at Stage 4 (ADR 0004). Before then the house has eyes and, from
Stage 3, a voice, but no mouth. The owner asked (gloss #23) whether the existing Hue
porch bulb could be the mouth in the meantime. A Hue bridge takes about 10 commands a
second to one light, with about 55 ms latency (TS-004 E8, E11, E12), and one bulb can't
make a mouth shape. The lip trial ([results](../trades/results/TS-004/README.md)) showed
the same line as LED lips and as two styles of Hue glow, so the owner could decide by
watching.

**This draft states Claude's lean (B1); the owner may choose B0 or B2 instead.**

## Decision

From Stage 3 until the LED lips are installed, we will use the Hue porch bulb as a
**steady glow mouth** (TS-004 option B1): it breathes slowly in the theme color while the
monster sleeps, and goes to one bright level while a voice clip plays, set by a small
sender that obeys the brain over MQTT and talks to the Hue bridge on the home network.

## Consequences

- A new limb (the glow-mouth sender) and a new message, brain → glow mouth, defined in
  `shared/` with an ICD: a message-format change, so its format comes to the owner first.
  New requirements for it at Stage 3; it is retired, or kept as an accent light, at Stage 4.
- The brain already knows when a clip plays (FPP's status, ICD-003); nothing else is
  needed. Following the voice (B2) would also need each clip's loudness or lip track.
- The bulb is also the household's porch light: during show hours the sender owns it
  (no Hue app schedules on it), and when the sender stops or the show ends it leaves the
  bulb as a plain porch light, since the bulb holds its last setting.
- A Hue bridge app key, kept out of the repo like any secret.
- A simulator: the house preview draws the glow, as the trial does.
- Brightness near neighbors falls under the same cap as the lips (TBD-027).
- Costs nothing to buy; the bulb and bridge are owned.

## Alternatives considered

- **B0, no interim:** the porch bulb stays a porch light and the mouth waits for Stage 4.
  Nothing to build or retire; the house has no mouth for one or two stages.
- **B2, the glow follows the voice:** livelier (a pulse per syllable or so, 10 changes a
  second), but needs each clip's loudness or lip track fed to the sender, work the LED
  lips replace a stage later.

## Links

- [TS-004](../trades/TS-004-lip-lights.md) §4 (Part B), §5 (E8, E11–E15), §8.
- [Lip trial results](../trades/results/TS-004/README.md), trial code `trials/ts-004-lip-lights/`.
- Gloss #23 (2026-11-23), the owner's question.
