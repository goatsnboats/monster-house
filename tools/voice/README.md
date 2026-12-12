# tools/voice: the theme's voice clips

Makes and checks the audio in `themes/<theme>/audio/` (ICD-005). Clip names come from the
theme's `settings.yaml` pools; the words come from `themes/<theme>/lines.yaml`.

## How to run it

From the repository root:

```bash
.venv/bin/python -m tools.voice check                        # every clip: line, file, format, loudness
.venv/bin/python -m tools.voice standins --lower             # Piper stand-ins for every clip
.venv/bin/python -m tools.voice standins --lower greet_02    # just one
.venv/bin/python -m tools.voice convert ~/somewhere/greet_01.m4a bye_02.m4a   # phone recordings
.venv/bin/python -m tools.voice convert IMG_0042.m4a --clip burp_01           # a file not named after its clip
```

`--theme christmas` before the command works on another theme.

- **convert** takes anything ffmpeg reads (a phone's `.m4a`, `.mp3`, `.wav`...) and makes
  the clip: WAV, 48 kHz, mono, 16-bit, the silence trimmed from both ends, -18 LUFS
  with peaks under -1.5 dBTP. The file's name (without the extension) is the clip's
  name, so name recordings after their clips. `--lower` lowers the voice about 4
  semitones at the same length.
- **standins** speaks each clip's line with local-llm's Piper text-to-speech
  (127.0.0.1:10200, its default voice; no voice is named, so nothing is downloaded). It
  never replaces a clip the owner recorded, unless `--force`.
- **check** lists each clip's length, loudness and source, and exits non-zero if a clip
  has no line, no file, or the wrong format.

`audio/sources.yaml` records where each clip came from (stand-in or recording).

Needs `ffmpeg` on the PATH. Tests: `tests/test_voice.py`.
