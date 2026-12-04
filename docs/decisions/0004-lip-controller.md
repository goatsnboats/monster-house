# 0004 — The lip lights run WLED on a QuinLED controller

> **Status:** Accepted (owner, 2026-12-04, in session) · **Date:** 2026-12-04 · **Deciders:** owner · **Supersedes:** — · **Trade study:** [TS-004](../trades/TS-004-lip-lights.md) (Part A)

## Context

The LED lips need a controller that takes Falcon Player's lip frames and drives the two
strips (upper lip under the porch roof, lower lip on the railing). The architecture had
WLED on a QuinLED Dig-Quad from the start, but no study had chosen it (gloss #22). TS-004
compared four options with weights the owner set on 2026-11-30.

## Decision

**WLED, on a QuinLED board** (the Dig-Quad, or its fused, cased successor if the Dig-Quad
is no longer sold at the Stage 4 purchase). The owner, 2026-12-04: "I think I like a1 with
the outdoor board", choosing the QuinLED's fused outputs for a board that sits outdoors
all season over the cheaper Gledopto, which scored within 5 points.

## Consequences

- MTH-001 to MTH-003, ICD-006 and architecture §5 stand as written: they already assume
  WLED on a QuinLED.
- FPP streams lip frames to WLED over Wi-Fi (DDP). When FPP stops, WLED falls back on its
  own to the idle breathe (MTH-001), so the lips fail friendly.
- The risk to watch is lip sync over the porch Wi-Fi: measured in Stage 4 (VE-401). If
  it fails SYS-022, the fallback is a wired connection (a WLED board with Ethernet, or a
  show controller), a new decision.
- The lip simulator mimics WLED's DDP input and its fall-back-to-breathe behavior.
- About $45 for the board, roughly $30 more than the Gledopto.

## Alternatives considered

- **WLED on a Gledopto ESP32 board:** 455 vs 450, the same firmware for about €16, but
  no fuses documented; the fuse and box would be ours. Not chosen: the owner preferred the
  outdoor-made board.
- **A show controller FPP drives directly (Falcon F16V5):** best lip sync on wired
  Ethernet, but $280+ and dark when FPP is quiet (330).
- **ESPixelStick on an ESP32:** cheap, but an unreliable idle effect and more setup (340).
- Screened out: the brain driving the lips without FPP, DMX, a pixel cape on the porch Pi.

Part B of TS-004 (the Hue porch bulb as an interim glow mouth) is still open; it will get
its own decision.

## Links

- [TS-004](../trades/TS-004-lip-lights.md), gloss #22 and #23.
