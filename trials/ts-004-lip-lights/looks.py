"""TS-004 trial: the two looks as numbers, with no drawing (so they can be tested).

(a) LED lips: a brightness profile along each lip, from the lip track (or WLED's breathe).
(b) Hue glow mouth: one bulb's brightness, as the Hue bridge would really show it.

Throwaway trial code: nothing outside trials/ts-004-lip-lights/ imports it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import lip_track as track

PROFILE_SAMPLES = 48     # brightness samples along each lip (the diffuser blurs the LEDs)
EDGE = 0.04              # soft edge of a lit span, as a fraction of the lip


# ── (a) LED lips ────────────────────────────────────────────────────────────────────

def span_profile(span: float, level: float, middle: float = 0.0, n: int = PROFILE_SAMPLES) -> list[float]:
    """Brightness at n points along a lip: `span` of it lit, centered, at `level`;
    `middle` adds a bump at the center (the AI shape's lower lip)."""
    out = []
    for i in range(n):
        x = abs((i + 0.5) / n - 0.5) * 2                          # 0 at the middle, 1 at the ends
        lit = min(1.0, max(0.0, (span + EDGE - x) / (2 * EDGE)))   # soft edge around x = span
        bump = middle * math.exp(-(x / 0.35) ** 2)
        out.append(min(1.0, level * lit + bump * lit))
    return out


def led_profiles(t: float) -> tuple[list[float], list[float], str]:
    """(upper, lower, label) at scene time t: FPP's frames while streaming, else
    WLED's own breathe over the whole lip (MTH-001)."""
    shape = track.lip_frame_shape(t)
    if shape is None:
        level = track.breathe(t, 0.12, 0.5)
        whole = span_profile(1.0, level)
        return whole, whole, "WLED breathe"
    name = track.shape_at(math.floor(track.line_time(t) / track.FRAME_S) * track.FRAME_S) or "rest"
    return (span_profile(shape.upper_span, shape.upper_level),
            span_profile(shape.lower_span, shape.lower_level, shape.lower_middle),
            f"mouth: {name}")


# ── (b) The Hue glow mouth ──────────────────────────────────────────────────────────

ASLEEP_LOW, ASLEEP_HIGH = 0.10, 0.35     # the bulb's breathe (judgment)
TALK_LOW, TALK_HIGH = 0.45, 1.0          # "follow": brightness range while talking (judgment)
STEADY_TALK = 0.9                        # "steady": one level while talking (judgment)


def openness_envelope(t: float, attack_s: float = 0.04, release_s: float = 0.15, step: float = 0.005) -> float:
    """How open the mouth is at scene time t, smoothed like a loudness meter: quick to
    rise, slower to fall. 0 outside the line."""
    level, s = 0.0, track.LINE_AT - 0.2
    while s <= t:
        target = track.SHAPES[track.shape_at(track.line_time(s))].openness if track.talking(s) else 0.0
        tau = attack_s if target > level else release_s
        level += (target - level) * (1 - math.exp(-step / tau))
        s += step
    return level


def hue_wanted(t: float, style: str) -> float:
    """What the brain (or FPP) would like the bulb to show at scene time t.
    style "follow": brightness follows the voice; "steady": one bright level while talking."""
    if not track.talking(t):
        return track.breathe(t, ASLEEP_LOW, ASLEEP_HIGH)
    if style == "steady":
        return STEADY_TALK
    return TALK_LOW + (TALK_HIGH - TALK_LOW) * openness_envelope(t)


@dataclass
class HueBulb:
    """One Hue bulb behind the bridge's REST API (TS-004 E8, E11-E13).

    The sender sends one command every 1/rate_hz seconds with the brightness wanted at
    that moment. Each reaches the bulb latency_s later, and the bulb fades from where it is
    to the new level over transition_s (100 ms is the API's smallest non-zero step).
    """
    style: str = "follow"
    rate_hz: float = 10.0
    latency_s: float = 0.06
    transition_s: float = 0.1
    commands: list[tuple[float, float, float]] = field(default_factory=list)   # (arrives, from, to)

    def run(self, seconds: float) -> None:
        """Work out every command over a scene of `seconds`."""
        self.commands = []
        level = hue_wanted(0.0, self.style)
        k = 0
        while (sent := k / self.rate_hz) < seconds:
            arrives = sent + self.latency_s
            start = self.level_at(arrives) if self.commands else level
            self.commands.append((arrives, start, hue_wanted(sent, self.style)))
            k += 1

    def level_at(self, t: float) -> float:
        """The bulb's brightness at scene time t (0..1)."""
        if not self.commands or t < self.commands[0][0]:
            return hue_wanted(0.0, self.style)
        last = self.commands[0]
        for c in self.commands:
            if c[0] > t:
                break
            last = c
        arrives, start, end = last
        f = 1.0 if self.transition_s <= 0 else min(1.0, (t - arrives) / self.transition_s)
        return start + (end - start) * f
