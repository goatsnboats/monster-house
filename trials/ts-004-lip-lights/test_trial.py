"""Tests for the TS-004 trial's logic (not run by the main suite; see README.md)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import lip_track as track  # noqa: E402
import looks  # noqa: E402


def test_every_shape_in_the_line_is_defined_and_times_rise():
    starts = [s for s, _ in track.LINE]
    assert starts == sorted(starts) and starts[-1] < track.LINE_SECONDS
    assert {n for _, n in track.LINE} <= set(track.SHAPES)


def test_shape_at_holds_until_the_next_shape():
    assert track.shape_at(0.11) == "AI"
    assert track.shape_at(0.29) == "AI"
    assert track.shape_at(0.30) == "etc"
    assert track.shape_at(-0.1) is None and track.shape_at(track.LINE_SECONDS) is None


def test_wled_breathes_until_fpp_streams_and_after_its_timeout():
    assert looks.led_profiles(1.0)[2] == "WLED breathe"
    assert looks.led_profiles(track.LINE_AT + 0.1)[2].startswith("mouth:")
    after = track.LINE_AT + track.LINE_SECONDS
    assert looks.led_profiles(after + 0.5)[2] == "mouth: rest"          # FPP stopped; WLED still waiting
    assert looks.led_profiles(after + track.WLED_TIMEOUT_S + 0.1)[2] == "WLED breathe"


def test_rest_lights_the_center_third_only():
    p = looks.span_profile(1 / 3, 0.35)
    n = len(p)
    assert p[n // 2] == 0.35 and p[0] == 0.0 and p[-1] == 0.0
    lit = sum(1 for v in p if v > 0.17)
    assert abs(lit / n - 1 / 3) < 0.06


def test_lip_frames_hold_for_a_whole_frame():
    t = track.LINE_AT + 0.30 + 0.01            # "etc" started at 0.30, mid-frame
    assert looks.led_profiles(t)[2] == "mouth: etc"
    t = track.LINE_AT + 0.36 + 0.01            # "E" starts at 0.36, but the frame began at 0.35
    assert looks.led_profiles(t)[2] == "mouth: etc"


def test_hue_bulb_sends_at_its_rate_and_lags():
    bulb = looks.HueBulb("steady", rate_hz=10, latency_s=0.06, transition_s=0.1)
    bulb.run(2.0)
    assert len(bulb.commands) == 20
    assert all(0.0 <= c[2] <= 1.0 for c in bulb.commands)
    on = looks.HueBulb("steady")
    on.run(track.SCENE_SECONDS)
    start = track.LINE_AT
    assert on.level_at(start + 0.05) < looks.STEADY_TALK          # not there yet: latency
    assert abs(on.level_at(start + 0.06 + 0.1 + 0.01) - looks.STEADY_TALK) < 1e-6


def test_follow_glow_is_brighter_on_open_shapes():
    ai = track.LINE_AT + 0.25                  # end of "Hi" (AI, wide open)
    rest = track.LINE_AT + 0.84                # end of the pause after "there!"
    assert looks.hue_wanted(ai, "follow") > looks.hue_wanted(rest, "follow") + 0.2
