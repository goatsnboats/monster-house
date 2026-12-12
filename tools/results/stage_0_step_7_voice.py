"""Check that the fake Falcon Player plays each Halloween clip for its real length.

    .venv/bin/python -m tools.results.stage_0_step_7_voice          # pretend clock only
    .venv/bin/python -m tools.results.stage_0_step_7_voice --live   # also through the broker

Pretend clock: sim.fake_fpp's player, stepped 10 ms at a time, from "playing" to "idle".
Live: the real `python -m sim.fake_fpp` as its own program, sent each clip's start over
MQTT like the brain does, timed from the start to "idle" on the wall clock. Don't use
--live while a show (bin/monster) is running: its brain would hear the clips too.
Writes docs/results/stage-0-step-7/clip-lengths.json.
"""

from __future__ import annotations

import argparse
import json
import queue
import subprocess
import sys
import time
from pathlib import Path

from shared import topics
from shared.mqtt_client import connect, new_client
from sim.fake_fpp import FakeFpp
from tools.voice import audio
from tools.voice.__main__ import theme_clips

REPO_ROOT = Path(__file__).resolve().parents[2]
AUDIO = REPO_ROOT / "themes" / "halloween" / "audio"
OUT = REPO_ROOT / "docs" / "results" / "stage-0-step-7" / "clip-lengths.json"
STEP = 0.01
LIVE_TOLERANCE_S = 0.15       # the fake FPP's 50 ms loop, plus MQTT round trips


def pretend(clip: str) -> float:
    """Seconds from "playing" to "idle" in the fake FPP, on a pretend clock."""
    fpp = FakeFpp(AUDIO)
    fpp.start(clip, 0.0)
    t = 0.0
    while not fpp.tick(t):
        t = round(t + STEP, 6)
    return t


def live(clips: list[str]) -> dict[str, float]:
    """Seconds from start to "idle" through the broker, with the real fake FPP running."""
    proc = subprocess.Popen([sys.executable, "-m", "sim.fake_fpp", "--seconds", str(30 + 6 * len(clips))],
                            cwd=REPO_ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    inbox: queue.Queue = queue.Queue()
    client = new_client("step7-check")
    client.on_message = lambda _c, _u, m: inbox.put((time.monotonic(), m.topic, m.payload))
    connect(client)
    client.subscribe(topics.FPP_STATUS)
    client.loop_start()
    results = {}
    try:
        time.sleep(2.0)                                  # let the fake FPP connect
        for clip in clips:
            while not inbox.empty():
                inbox.get_nowait()
            t0 = time.monotonic()
            client.publish(topics.fpp_playlist_start(clip), b"", qos=1)
            seen_playing = False
            while True:
                t, _topic, payload = inbox.get(timeout=15)
                text = payload.decode(errors="replace")
                if "playing" in text:
                    seen_playing = True
                elif "idle" in text and seen_playing:
                    results[clip] = round(t - t0, 3)
                    break
            time.sleep(0.3)
    finally:
        client.loop_stop()
        client.disconnect()
        proc.terminate()
        proc.wait(timeout=5)
    return results


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--live", action="store_true")
    args = p.parse_args(argv)
    clips = theme_clips("halloween")
    rows, ok = [], True
    measured = live(clips) if args.live else {}
    print(f"{'clip':12s} {'wav s':>6s} {'pretend':>8s} {'live':>6s}")
    for clip in clips:
        wav = round(audio.seconds(AUDIO / f"{clip}.wav"), 3)
        fake = pretend(clip)
        row = {"clip": clip, "wav_s": wav, "pretend_s": fake, "live_s": measured.get(clip)}
        good = abs(fake - wav) <= STEP and (not args.live or abs(measured[clip] - wav) <= LIVE_TOLERANCE_S)
        ok &= good
        rows.append(row)
        live_text = f"{measured[clip]:6.2f}" if clip in measured else "     -"
        print(f"{clip:12s} {wav:6.2f} {fake:8.2f} {live_text}  {'ok' if good else 'WRONG'}")
    OUT.write_text(json.dumps({"date": time.strftime("%Y-%m-%d"), "live": args.live,
                               "live_tolerance_s": LIVE_TOLERANCE_S, "clips": rows}, indent=2) + "\n")
    print("all clip lengths match" if ok else "SOME CLIP LENGTHS ARE WRONG")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
