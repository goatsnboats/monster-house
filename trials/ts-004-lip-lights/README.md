# TS-004 trial: LED lips or a Hue glow mouth, on the house preview

Throwaway code for [TS-004](../../docs/trades/TS-004-lip-lights.md) Part B (§2.1). It
imports `sim/` and `eyes/`; nothing outside this folder imports it.

One voice line ("Hi there! Ooh, I love your costume!") played on the house preview in
four looks, over the same 11-second scene: asleep, waking, the line, listening.

| Look | What it shows |
|---|---|
| `led-straight` | The LED lips as the layout has them (porch roof edge, railing), showing architecture §5's mouth shapes; WLED's own breathe when FPP isn't streaming |
| `led-smile` | The same, on Step 5's "both lips curved" mouth |
| `hue-follow` | The Hue porch bulb only: breathes, and while talking its brightness follows the voice, at the bridge's real rate |
| `hue-steady` | The Hue porch bulb only: breathes, and goes to one bright level while talking |

- `voice.py`: the line spoken by local-llm's Piper service (default voice), natural and lowered.
- `lip_track.py`: the line as a timed list of mouth shapes, the shape table, the scene.
- `looks.py`: each look as numbers (LED brightness along each lip; the Hue bulb model).
- `trial.py`: the drawing (a subclass of the house preview), the clips, the live window.
- `test_trial.py`: tests for the two modules above.

## Run

```bash
.venv/bin/python trials/ts-004-lip-lights/voice.py             # the voice line (needs local-llm's Piper on 127.0.0.1:10200)
.venv/bin/python trials/ts-004-lip-lights/trial.py clips       # clips, figures, logs -> docs/trades/results/TS-004/
.venv/bin/python trials/ts-004-lip-lights/trial.py clips --software   # without a GPU (Mesa llvmpipe), about 30 s
.venv/bin/python trials/ts-004-lip-lights/trial.py live        # a window at the desktop (no broker needed)
.venv/bin/python -m pytest trials/ts-004-lip-lights            # the trial's tests (not in the main suite)
```

Live window keys: `v` next look, `Space` replay, `d` dusk, `Esc` quit. The scene loops.
`clips` needs `ffmpeg` and the voice files from `voice.py`; it puts the voice into each
MP4 (natural, and a `-lower` copy). The live window is silent.

## The models, in short

- **Lip track:** a phoneme list timed by hand to the Piper voice (no recordings of the
  monster exist yet; xLights will make the real ones the same way, from the text). One frame every 50 ms, holding the shape
  at the frame's start, as an FPP sequence does. When the line ends, the lips hold
  `rest` for WLED's 2 s timeout, then WLED breathes again (MTH-001).
- **Hue bulb:** one command every 0.1 s (10 a second, Signify's guidance for one light),
  each arriving 60 ms later and fading over 100 ms (the API's smallest transition step).
  `looks.HueBulb` takes other rates and latencies.
- **Drawing:** the bulb is the porch sconce right of the door (photo px 778, 1022); its
  level brightens or darkens the photo's porch around it, plus a glow on the bulb.
