"""Speaking a line with local-llm's Piper service (its documented text-to-speech on
127.0.0.1:10200, Wyoming protocol), the way TS-004's trial did.

No voice is named, so the service uses its default voice and downloads nothing new.
"""

from __future__ import annotations

import json
import socket
import wave
from pathlib import Path

HOST, PORT = "127.0.0.1", 10200


def _send(sock: socket.socket, kind: str, data: dict) -> None:
    body = json.dumps(data).encode()
    sock.sendall(json.dumps({"type": kind, "data_length": len(body)}).encode() + b"\n" + body)


def _read(f) -> tuple[str, dict, bytes]:
    """One Wyoming event: a JSON header line, then optional data and payload bytes."""
    line = f.readline()
    if not line:
        raise ConnectionError("Piper closed the connection")
    header = json.loads(line)
    data = dict(header.get("data") or {})
    if header.get("data_length"):
        data.update(json.loads(f.read(header["data_length"])))
    payload = f.read(header["payload_length"]) if header.get("payload_length") else b""
    return header["type"], data, payload


def synthesize(text: str, out: Path, host: str = HOST, port: int = PORT) -> None:
    """Speak `text` in the service's default voice into a WAV file at `out`."""
    with socket.create_connection((host, port), timeout=30) as sock:
        _send(sock, "synthesize", {"text": text})
        f = sock.makefile("rb")
        fmt, pcm = {}, bytearray()
        while True:
            kind, data, payload = _read(f)
            if kind == "audio-start":
                fmt = data
            elif kind == "audio-chunk":
                pcm += payload
            elif kind == "audio-stop":
                break
            elif kind == "error":
                raise RuntimeError(f"Piper said: {data}")
    with wave.open(str(out), "wb") as w:
        w.setnchannels(fmt["channels"])
        w.setsampwidth(fmt["width"])
        w.setframerate(fmt["rate"])
        w.writeframes(bytes(pcm))
