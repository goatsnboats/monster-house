"""Voice clips for a theme.

    .venv/bin/python -m tools.voice standins [--lower] [--force] [CLIP ...]
    .venv/bin/python -m tools.voice convert FILE ... [--clip NAME] [--lower]
    .venv/bin/python -m tools.voice check

standins  speaks each clip's line (themes/<theme>/lines.yaml) with local-llm's Piper and
          saves it in the theme's audio format. Never replaces the owner's recordings
          unless --force.
convert   turns recordings (phone .m4a, .mp3, .wav...) into clips. The clip name is the
          file's name without its extension (greet_01.m4a -> greet_01), or --clip.
check     every clip in the theme's pools has a line and an audio file in the right
          format; prints each clip's length and where it came from.

Clip names come from the theme's settings.yaml, never from this code. Where each clip
came from is kept in themes/<theme>/audio/sources.yaml.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
import tempfile
from pathlib import Path

import yaml

from brain.settings import THEMES_DIR, load_theme_settings
from tools.voice import audio, piper

STANDIN = "Piper stand-in (local-llm, default voice{})"
RECORDED = "owner recording"
LOUDNESS_TOLERANCE = 1.0    # LU either side of the target


def theme_clips(theme: str) -> list[str]:
    """Every clip name in the theme's pools, in pool order, each once."""
    seen: list[str] = []
    for names in load_theme_settings(theme, THEMES_DIR).clips.values():
        seen += [n for n in names if n not in seen]
    return seen


def load_lines(theme: str) -> dict[str, dict]:
    path = THEMES_DIR / theme / "lines.yaml"
    return {str(k): dict(v) for k, v in (yaml.safe_load(path.read_text()) or {}).items()}


def load_sources(theme: str) -> dict[str, str]:
    path = THEMES_DIR / theme / "audio" / "sources.yaml"
    return dict(yaml.safe_load(path.read_text()) or {}) if path.exists() else {}


def save_sources(theme: str, sources: dict[str, str]) -> None:
    path = THEMES_DIR / theme / "audio" / "sources.yaml"
    header = ("# Where each clip in this folder came from (written by tools/voice).\n"
              "# A clip marked as the owner's recording is never replaced by a stand-in.\n")
    path.write_text(header + yaml.safe_dump(dict(sorted(sources.items())), sort_keys=False, allow_unicode=True))


def standins(args) -> int:
    clips, lines, sources = theme_clips(args.theme), load_lines(args.theme), load_sources(args.theme)
    wanted = args.clips or clips
    unknown = [c for c in wanted if c not in clips]
    if unknown:
        print(f"not in the theme's pools: {', '.join(unknown)}", file=sys.stderr)
        return 2
    out_dir = THEMES_DIR / args.theme / "audio"
    with tempfile.TemporaryDirectory(prefix="mh-voice-") as tmp:
        for clip in wanted:
            if sources.get(clip, "").startswith(RECORDED) and not args.force:
                print(f"{clip:12s} kept: {sources[clip]}")
                continue
            if clip not in lines:
                print(f"{clip:12s} skipped: no line in lines.yaml", file=sys.stderr)
                continue
            text = lines[clip].get("say") or lines[clip]["line"]
            raw = Path(tmp) / f"{clip}.wav"
            piper.synthesize(text, raw)
            length = audio.to_clip(raw, out_dir / f"{clip}.wav", lower=args.lower)
            sources[clip] = STANDIN.format(", lowered" if args.lower else "")
            print(f"{clip:12s} {length:5.2f} s  {text}")
    save_sources(args.theme, sources)
    return 0


def convert(args) -> int:
    clips, sources = theme_clips(args.theme), load_sources(args.theme)
    if args.clip and len(args.files) != 1:
        print("--clip works with one file at a time", file=sys.stderr)
        return 2
    out_dir = THEMES_DIR / args.theme / "audio"
    bad = 0
    for f in args.files:
        name = args.clip or f.stem
        if name not in clips:
            print(f"{f.name}: '{name}' isn't a clip in the theme's pools ({', '.join(clips)})", file=sys.stderr)
            bad += 1
            continue
        length = audio.to_clip(f, out_dir / f"{name}.wav", lower=args.lower)
        sources[name] = f"{RECORDED} ({f.name}, converted {dt.date.today().isoformat()}"
        sources[name] += ", lowered)" if args.lower else ")"
        print(f"{name:12s} {length:5.2f} s  from {f.name}")
    save_sources(args.theme, sources)
    return 1 if bad else 0


def check(args) -> int:
    clips, lines, sources = theme_clips(args.theme), load_lines(args.theme), load_sources(args.theme)
    out_dir = THEMES_DIR / args.theme / "audio"
    problems = []
    print(f"{'clip':12s} {'seconds':>7s}  {'LUFS':>6s}  source")
    for clip in clips:
        if clip not in lines:
            problems.append(f"{clip}: no line in lines.yaml")
        path = out_dir / f"{clip}.wav"
        if not path.exists():
            problems.append(f"{clip}: no {path.name}")
            print(f"{clip:12s} {'-':>7s}  {'-':>6s}  (no audio)")
            continue
        info = audio.describe(path)
        if (info["rate"], info["channels"], info["bits"]) != (audio.RATE, 1, 16):
            problems.append(f"{clip}: {info['rate']} Hz, {info['channels']} channels, {info['bits']} bit")
        lufs = audio.loudness(path)
        if abs(lufs - audio.LOUDNESS_LUFS) > LOUDNESS_TOLERANCE:
            problems.append(f"{clip}: loudness {lufs:.1f} LUFS, not {audio.LOUDNESS_LUFS}")
        print(f"{clip:12s} {info['seconds']:7.2f}  {lufs:6.1f}  {sources.get(clip, '?')}")
    extra = sorted({p.stem for p in out_dir.glob("*.wav")} - set(clips)) if out_dir.exists() else []
    for name in extra:
        print(f"note: {name}.wav isn't in any pool")
    for p in problems:
        print("PROBLEM", p)
    print(f"{len(clips)} clips, {len(problems)} problems")
    return 1 if problems else 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.voice", description=__doc__.split("\n\n")[0])
    p.add_argument("--theme", default="halloween")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("standins", help="speak each line with Piper")
    s.add_argument("clips", nargs="*")
    s.add_argument("--lower", action="store_true", help="about 4 semitones lower")
    s.add_argument("--force", action="store_true", help="replace the owner's recordings too")
    s.set_defaults(run=standins)
    c = sub.add_parser("convert", help="turn recordings into clips")
    c.add_argument("files", nargs="+", type=Path)
    c.add_argument("--clip", help="the clip name, when the file isn't named after it")
    c.add_argument("--lower", action="store_true", help="about 4 semitones lower")
    c.set_defaults(run=convert)
    k = sub.add_parser("check", help="every clip has a line and a file in the right format")
    k.set_defaults(run=check)
    args = p.parse_args(argv)
    try:
        return args.run(args)
    except (audio.AudioError, OSError, RuntimeError) as err:
        print(err, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
