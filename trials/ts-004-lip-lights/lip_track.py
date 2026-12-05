"""TS-004 trial: a lip track for one voice line, and the scene around it.

Throwaway trial code (trade-study skill): nothing outside trials/ts-004-lip-lights/
imports it.

Where the track comes from: a hand-timed phoneme list, not a clip's loudness. There are
no voice recordings yet (Step 7), so the line is spoken by a text-to-speech voice
(voice.py) and the shapes are timed to it. The real lips will be driven the same way: xLights
breaks a line into mouth shapes from its text (architecture §5, "How talking works"),
using the Preston Blair set (AI, E, O, U, etc, FV, L, MBP, WQ, rest). A timed list of
those shapes is the closest stand-in for an xLights lip sequence; a loudness curve
couldn't tell O from E, so it couldn't show the mouth-shape table at all. The Hue look
uses the same track, reduced to one number (how open the mouth is).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

LINE_TEXT = "Hi there! Ooh, I love your costume!"

# (start, shape) in seconds from the start of the line; each shape holds until the next.
# Timed by hand (2026-12-04) to the line as local-llm's Piper service speaks it in its
# default voice (voice.py; docs/trades/results/TS-004/audio/line-natural.wav), from the
# recording's loudness: "Hi there!" 0.05-0.53 s, a pause, "Ooh, I" 0.85-1.28 s, "love"
# 1.32-1.49 s, "your costume!" 1.54-2.14 s. The lowered copy has the same timing.
LINE: list[tuple[float, str]] = [
    (0.00, "rest"), (0.05, "etc"), (0.10, "AI"),                  # Hi
    (0.30, "etc"), (0.36, "E"), (0.46, "etc"), (0.53, "rest"),    # there!
    (0.85, "O"), (0.92, "U"),                                     # Ooh,
    (1.04, "AI"),                                                 # I
    (1.30, "L"), (1.36, "AI"), (1.46, "FV"),                      # love
    (1.52, "etc"), (1.56, "O"), (1.62, "etc"),                    # your
    (1.65, "AI"), (1.76, "etc"),                                  # cos-
    (1.82, "etc"), (1.86, "U"), (2.04, "MBP"), (2.12, "rest"),    # -tume!
]
LINE_SECONDS = 2.32


@dataclass(frozen=True)
class LipShape:
    """One mouth shape on the two LED lips. `span` is the lit length as a fraction of the
    lip (centered); `level` is its brightness, 0..1 of the cap."""
    upper_span: float
    upper_level: float
    lower_span: float
    lower_level: float
    lower_middle: float = 0.0    # extra brightness at the middle of the lower lip
    openness: float = 0.0        # how open the mouth is, 0..1 (drives the Hue look)


# Architecture §5's table, then Claude's guesses for the in-between shapes it leaves open
# ("FV, L, WQ, etc.: in-between variations"). A strip can't get thinner, so "long and
# thin" (E) is drawn long and dimmer.
SHAPES: dict[str, LipShape] = {
    "rest": LipShape(1 / 3, 0.35, 1 / 3, 0.35, openness=0.0),          # §5: center third, dim
    "MBP":  LipShape(1 / 3, 1.00, 1 / 3, 1.00, openness=0.1),          # §5: center third, bright
    "E":    LipShape(0.90, 0.55, 0.90, 0.55, openness=0.6),            # §5: long and thin
    "AI":   LipShape(1.00, 1.00, 1.00, 1.00, lower_middle=0.6, openness=1.0),  # §5: full, lower middle brighter
    "O":    LipShape(0.25, 1.00, 0.25, 1.00, openness=0.8),            # §5: short center segment
    # In-betweens (guesses, to tune in xLights later)
    "U":    LipShape(0.16, 0.90, 0.16, 0.90, openness=0.6),
    "WQ":   LipShape(0.20, 0.80, 0.20, 0.80, openness=0.5),
    "FV":   LipShape(0.50, 0.70, 0.30, 0.95, openness=0.4),
    "L":    LipShape(0.60, 0.75, 0.60, 0.60, openness=0.6),
    "etc":  LipShape(0.60, 0.60, 0.60, 0.60, openness=0.5),
}


def shape_at(t: float) -> str | None:
    """The mouth shape `t` seconds into the line, or None outside it."""
    if t < 0 or t >= LINE_SECONDS:
        return None
    current = LINE[0][1]
    for start, shape in LINE:
        if start > t:
            break
        current = shape
    return current


# ── The scene: the same 11 seconds for every look ──────────────────────────────────────

WAKE_AT = 3.0           # the eyes open
LINE_AT = 4.0           # FPP starts the clip: voice and lip frames together
WLED_TIMEOUT_S = 2.0    # WLED goes back to its own effect this long after frames stop (E1: 1-2 s)
SCENE_SECONDS = 11.0
FRAME_S = 0.05          # lip-sequence frame time (xLights' usual 50 ms; judgment)
BREATHE_PERIOD_S = 5.0  # a slow breathe (judgment; WLED's speed and the bulb's are settings)


def line_time(t: float) -> float:
    return t - LINE_AT


def talking(t: float) -> bool:
    """True while the voice line plays."""
    return 0.0 <= line_time(t) < LINE_SECONDS


def fpp_streaming(t: float) -> bool:
    """True while WLED shows FPP's frames rather than its own breathe (MTH-001)."""
    return 0.0 <= line_time(t) < LINE_SECONDS + WLED_TIMEOUT_S


def breathe(t: float, low: float, high: float) -> float:
    """A slow sine breathe between low and high."""
    return low + (high - low) * 0.5 * (1 - math.cos(2 * math.pi * t / BREATHE_PERIOD_S))


def lip_frame_shape(t: float) -> LipShape | None:
    """The shape on the LED lips at scene time t, as FPP sends it: one frame every
    FRAME_S, holding the shape at the frame's start. None while WLED breathes."""
    if not fpp_streaming(t):
        return None
    lt = math.floor(line_time(t) / FRAME_S) * FRAME_S
    return SHAPES[shape_at(lt) or "rest"]          # after the line: the rest shape until timeout


def scene_label(t: float) -> str:
    if t < WAKE_AT:
        return "asleep"
    if t < LINE_AT:
        return "waking"
    if talking(t):
        return f'talking: "{LINE_TEXT}"'
    return "listening"
