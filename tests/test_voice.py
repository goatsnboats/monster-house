"""Voice clips (Stage 0 Step 7): the theme's script, the audio format, and the tool's rules."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from brain.settings import THEMES_DIR
from sim.fake_fpp import FakeFpp
from tools.voice import __main__ as voice
from tools.voice import audio

needs_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")


def tone(path: Path, seconds: float = 1.0, rate: int = 44_100, pad: float = 0.5) -> Path:
    """A stereo test tone with silence before and after, like a phone recording."""
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    f"sine=frequency=330:sample_rate={rate}:duration={seconds}", "-af",
                    f"volume=0.3,adelay={int(pad * 1000)}:all=1,apad=pad_dur={pad}", "-ac", "2", str(path)],
                   check=True)
    return path


def test_every_halloween_clip_has_a_line_and_no_line_is_orphaned():
    clips = set(voice.theme_clips("halloween"))
    lines = voice.load_lines("halloween")
    assert clips == set(lines), "lines.yaml and settings.yaml's pools disagree"
    assert all(entry.get("line") for entry in lines.values())


def test_comment_pool_has_five_comments_and_the_giggle():
    pool = voice.load_theme_settings("halloween", THEMES_DIR).clips["comment"]
    assert len([c for c in pool if c.startswith("comment_")]) == 5 and "giggle_01" in pool


@needs_ffmpeg
def test_to_clip_makes_48k_mono_16bit_trimmed_and_level(tmp_path):
    src = tone(tmp_path / "in.wav", seconds=1.0, pad=0.5)
    length = audio.to_clip(src, tmp_path / "out.wav")
    info = audio.describe(tmp_path / "out.wav")
    assert (info["rate"], info["channels"], info["bits"]) == (48_000, 1, 16)
    assert 0.95 <= length <= 1.2                     # the half-second pads are trimmed
    assert abs(audio.loudness(tmp_path / "out.wav") - audio.LOUDNESS_LUFS) <= voice.LOUDNESS_TOLERANCE


@needs_ffmpeg
def test_lowered_keeps_the_length(tmp_path):
    src = tone(tmp_path / "in.wav", seconds=1.5, pad=0.0)
    plain = audio.to_clip(src, tmp_path / "plain.wav")
    low = audio.to_clip(src, tmp_path / "low.wav", lower=True)
    assert abs(plain - low) < 0.05


@pytest.fixture
def theme(tmp_path, monkeypatch):
    """A tiny theme with two clips, in a scratch themes folder."""
    src = THEMES_DIR / "halloween" / "settings.yaml"
    settings = yaml.safe_load(src.read_text())
    settings["clips"] = {pool: [] for pool in settings["clips"]}
    settings["clips"]["greet"] = ["greet_01"]
    settings["clips"]["bye"] = ["bye_01"]
    folder = tmp_path / "t"
    folder.mkdir()
    (folder / "settings.yaml").write_text(yaml.safe_dump(settings))
    (folder / "lines.yaml").write_text(yaml.safe_dump({"greet_01": {"line": "Hi!"}, "bye_01": {"line": "Bye!"}}))
    monkeypatch.setattr(voice, "THEMES_DIR", tmp_path)
    return folder


@needs_ffmpeg
def test_convert_names_clips_after_the_file_and_refuses_unknown_names(theme, tmp_path, capsys):
    good = tone(tmp_path / "greet_01.wav")
    bad = tone(tmp_path / "hello.wav")
    assert voice.main(["--theme", "t", "convert", str(good), str(bad)]) == 1
    assert (theme / "audio" / "greet_01.wav").exists()
    assert not (theme / "audio" / "hello.wav").exists()
    assert "isn't a clip" in capsys.readouterr().err
    assert voice.load_sources("t")["greet_01"].startswith(voice.RECORDED)


@needs_ffmpeg
def test_standins_never_replace_the_owners_recordings(theme, tmp_path, monkeypatch):
    voice.main(["--theme", "t", "convert", str(tone(tmp_path / "greet_01.wav"))])
    before = (theme / "audio" / "greet_01.wav").read_bytes()
    spoken = []
    monkeypatch.setattr(voice.piper, "synthesize", lambda text, out: (spoken.append(text), tone(out)))
    assert voice.main(["--theme", "t", "standins"]) == 0
    assert spoken == ["Bye!"]
    assert (theme / "audio" / "greet_01.wav").read_bytes() == before
    assert voice.load_sources("t")["bye_01"].startswith("Piper stand-in")
    assert voice.main(["--theme", "t", "check"]) == 0


def test_fake_fpp_plays_each_halloween_clip_for_its_length():
    folder = THEMES_DIR / "halloween" / "audio"
    for clip in voice.theme_clips("halloween"):
        wav = folder / f"{clip}.wav"
        if not wav.exists():
            continue
        fpp = FakeFpp(folder)
        fpp.start(clip, 0.0)
        assert fpp.tick(audio.seconds(wav) - 0.01) == []
        assert fpp.tick(audio.seconds(wav) + 0.01) != []
