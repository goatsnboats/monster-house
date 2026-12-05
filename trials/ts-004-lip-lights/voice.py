"""TS-004 trial: the voice line, spoken by local-llm's Piper service, natural and lowered.

    .venv/bin/python trials/ts-004-lip-lights/voice.py

Piper runs as local-llm's documented text-to-speech service on 127.0.0.1:10200 (Wyoming
protocol; local-llm docs/clients.md). This asks for the line in the service's default
voice (no voice named, so nothing new is downloaded), saves it as a WAV, and makes a
lowered copy with ffmpeg: about 4 semitones down at the same length, so one lip track
fits both. Throwaway trial code: nothing outside trials/ts-004-lip-lights/ imports it.
"""

from __future__ import annotations

import json
import socket
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import lip_track as track  # noqa: E402

AUDIO = HERE.parents[1] / "docs" / "trades" / "results" / "TS-004" / "audio"
HOST, PORT = "127.0.0.1", 10200
LOWER = 0.8          # pitch factor for the lowered copy (0.8 = about 4 semitones down)


def send(sock: socket.socket, kind: str, data: dict) -> None:
    body = json.dumps(data).encode()
    sock.sendall(json.dumps({"type": kind, "data_length": len(body)}).encode() + b"\n" + body)


def read(f) -> tuple[str, dict, bytes]:
    """One Wyoming event: a JSON header line, then optional data and payload bytes."""
    header = json.loads(f.readline())
    data = dict(header.get("data") or {})
    if header.get("data_length"):
        data.update(json.loads(f.read(header["data_length"])))
    payload = f.read(header["payload_length"]) if header.get("payload_length") else b""
    return header["type"], data, payload


def synthesize(text: str, out: Path) -> dict:
    """Speak `text` in the service's default voice into a WAV file; returns its format."""
    with socket.create_connection((HOST, PORT), timeout=30) as sock:
        send(sock, "synthesize", {"text": text})
        f = sock.makefile("rb")
        fmt, pcm = {}, bytearray()
        while True:
            kind, data, payload = read(f)
            if kind == "audio-start":
                fmt = data
            elif kind == "audio-chunk":
                pcm += payload
            elif kind == "audio-stop":
                break
            elif kind == "error":
                raise SystemExit(f"Piper said: {data}")
    with wave.open(str(out), "wb") as w:
        w.setnchannels(fmt["channels"])
        w.setsampwidth(fmt["width"])
        w.setframerate(fmt["rate"])
        w.writeframes(bytes(pcm))
    return {"rate": fmt["rate"], "width": fmt["width"], "channels": fmt["channels"],
            "seconds": round(len(pcm) / (fmt["rate"] * fmt["width"] * fmt["channels"]), 3)}


def lower(src: Path, out: Path, rate: int) -> None:
    """The same line about 4 semitones lower, the same length (pitch down, tempo back up)."""
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-af",
                    f"asetrate={rate * LOWER:.0f},atempo={1 / LOWER:.4f},aresample={rate}", str(out)], check=True)


def main() -> int:
    AUDIO.mkdir(parents=True, exist_ok=True)
    natural, low = AUDIO / "line-natural.wav", AUDIO / "line-lower.wav"
    info = synthesize(track.LINE_TEXT, natural)
    lower(natural, low, info["rate"])
    info.update({"text": track.LINE_TEXT, "service": f"Piper, {HOST}:{PORT} (local-llm), default voice",
                 "lowered_by": LOWER})
    (AUDIO / "voice.json").write_text(json.dumps(info, indent=2) + "\n")
    print(json.dumps(info, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
