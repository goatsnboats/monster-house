"""Turning any recording into a theme clip (ICD-005: 48 kHz, the same loudness for all).

The clip format, chosen here (a technical call, Stage 0 Step 7): WAV, 48 kHz, mono,
16-bit, silence trimmed from both ends, loudness -18 LUFS with peaks under -1.5 dBTP (-16 left the peakiest short clips 1-2 LU quiet)
(EBU R128, ffmpeg's two-pass `loudnorm`). Mono is fine (architecture §6).
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import wave
from pathlib import Path

RATE = 48_000
LOUDNESS_LUFS = -18.0
PEAK_DBTP = -1.5
LOWER = 0.8            # pitch factor for "lowered": about 4 semitones down, same length (TS-004)

# Trim quiet bits under -50 dB from the start and the end (the end by reversing), leaving
# 50 ms so a word isn't clipped.
TRIM = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse,"
        "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse")


class AudioError(Exception):
    """ffmpeg is missing or couldn't read the file; the message says which."""


def _ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe is None:
        raise AudioError("ffmpeg not found (install it, or check PATH with bash -lc)")
    return exe


def source_rate(src: Path) -> int:
    """The input's sample rate, read from ffmpeg's description of the file."""
    out = subprocess.run([_ffmpeg(), "-hide_banner", "-i", str(src)], capture_output=True, text=True).stderr
    m = re.search(r"Audio:.*?(\d+) Hz", out)
    if not m:
        raise AudioError(f"{src}: no audio found")
    return int(m.group(1))


def filters(src: Path, lower: bool) -> str:
    """The ffmpeg filter chain before loudness: optional lowering, mono, 48 kHz, trim."""
    chain = []
    if lower:
        rate = source_rate(src)
        chain.append(f"asetrate={rate * LOWER:.0f},atempo={1 / LOWER:.4f},aresample={rate}")
    chain += ["aformat=channel_layouts=mono", f"aresample={RATE}", TRIM]
    return ",".join(chain)


def to_clip(src: Path, out: Path, lower: bool = False) -> float:
    """Convert `src` (anything ffmpeg reads: m4a, mp3, wav...) into a theme clip at `out`.
    Returns the clip's length in seconds."""
    chain = filters(src, lower)
    target = f"I={LOUDNESS_LUFS}:TP={PEAK_DBTP}:LRA=11"
    # Pass 1: measure. loudnorm prints its numbers as JSON at the end of ffmpeg's log.
    run = subprocess.run([_ffmpeg(), "-hide_banner", "-nostats", "-i", str(src), "-af",
                          f"{chain},loudnorm={target}:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True)
    if run.returncode != 0:
        raise AudioError(f"{src}: ffmpeg couldn't read it: {run.stderr.strip().splitlines()[-1:]}")
    m = json.loads(run.stderr[run.stderr.rindex("{"):run.stderr.rindex("}") + 1])
    # Pass 2: one steady gain to the target (linear), so short clips don't "pump".
    measured = (f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
                f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    out.parent.mkdir(parents=True, exist_ok=True)
    run = subprocess.run([_ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-af",
                          f"{chain},loudnorm={target}:{measured}", "-ar", str(RATE), "-ac", "1",
                          "-c:a", "pcm_s16le", str(out)], capture_output=True, text=True)
    if run.returncode != 0:
        raise AudioError(f"{src}: ffmpeg couldn't convert it: {run.stderr.strip()}")
    return seconds(out)


def seconds(path: Path) -> float:
    """A WAV's length, read the same way the fake FPP reads it."""
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def describe(path: Path) -> dict:
    """Format facts about a WAV, for the check: rate, channels, bits, seconds."""
    with wave.open(str(path), "rb") as w:
        return {"rate": w.getframerate(), "channels": w.getnchannels(), "bits": 8 * w.getsampwidth(),
                "seconds": round(w.getnframes() / float(w.getframerate()), 3)}


def loudness(path: Path) -> float:
    """Integrated loudness (LUFS) as ffmpeg's loudnorm measures it."""
    run = subprocess.run([_ffmpeg(), "-hide_banner", "-nostats", "-i", str(path), "-af",
                          "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    return float(json.loads(run.stderr[run.stderr.rindex("{"):run.stderr.rindex("}") + 1])["input_i"])
