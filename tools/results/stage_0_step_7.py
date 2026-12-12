"""Make the eye-art figures for docs/results/stage-0-step-7/: options side by side.

    .venv/bin/python -m tools.results.stage_0_step_7              # on the GPU (EGL)
    .venv/bin/python -m tools.results.stage_0_step_7 --software   # without a GPU

Every picture is the real eye renderer. Options the theme can't set yet (lid and ring
colors, iris style, outline weight) are tried by patching a copy of eyes/shaders/eye.frag
for that one picture; the eyes themselves don't change until the owner picks.
Each option gets a close-up of one eye and both windows on the house at dusk.
"""

from __future__ import annotations

import argparse
import dataclasses
import tempfile
from pathlib import Path
from unittest import mock

import pygame

import eyes.render
from eyes.config import Window, hex_color, load_theme, load_window
from eyes.render import EyeRenderer, offscreen
from eyes.state import EyeState
from sim.house_layout import SIDES, load_layout
from sim.house_preview import render_png

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT = REPO_ROOT / "docs" / "results" / "stage-0-step-7" / "figures"
SHADER = (eyes.render.SHADER_DIR / "eye.frag").read_text()

CLOSE = (240, 320)                   # one eye, the sketch's 3 x 4 oval
HEIGHT = 1000                        # house picture height
CROP = (250, 290, 320, 130)          # the two windows, at HEIGHT (x, y, w, h), as Step 5
ZOOM = 1.5
DUSK = 2                             # the house preview's darkest dusk step
LOOK = (0.8, 4.0, 1.0)               # a kid on the walk, right of center (house m)

# --- what can be patched in the shader -------------------------------------------------
LID_LINE = "const vec3 LID   = vec3(0.294, 0.184, 0.525);  // #4b2f86"
RING_LINE = "const vec3 RING  = vec3(0.231, 0.165, 0.478);  // #3b2a7a"
IRIS_FILL = "eye = mix(eye, u_iris, fill(di - 62.0, px));"
RING_FILL = "eye = mix(eye, RING,   fill(abs(di - 59.0) - 3.0, px));"
OUTLINE = "fill(abs(sclera) - 4.0, px)"
LID_EDGES = ("fill(abs(dUp) - 3.5, px)", "fill(abs(dLo) - 3.5, px)")


def patched(changes: dict[str, str]) -> str:
    src = SHADER
    for old, new in changes.items():
        assert old in src, f"eye.frag no longer has {old!r}: update this tool"
        src = src.replace(old, new)
    return src


def matched_colors() -> dict[str, str]:
    """Lids and ring a darker shade of the iris, instead of the sketch's fixed purples."""
    return {LID_LINE: "#define LID (u_iris * 0.55)", RING_LINE: "#define RING (u_iris * 0.42)"}


def outline(sclera_half: float, lid_half: float) -> dict[str, str]:
    """Outline half-widths in sketch units (today 4 around the white, 3.5 on the lids)."""
    out = {OUTLINE: f"fill(abs(sclera) - {sclera_half:.1f}, px)"}
    for edge in LID_EDGES:
        out[edge] = edge.replace("3.5", f"{lid_half:.1f}")
    return out


IRIS_STYLES: list[tuple[str, dict[str, str]]] = [
    ("A. flat + thin ring (today)", {}),
    ("B. flat, no ring", {RING_FILL: "// no ring"}),
    ("C. bold ring", {RING_FILL: "eye = mix(eye, RING,   fill(abs(di - 57.0) - 6.0, px));"}),
    ("D. glow (light center)", {IRIS_FILL:
        "eye = mix(eye, mix(min(u_iris * 1.45 + 0.08, vec3(1.0)), u_iris * 0.8,"
        " smoothstep(28.0, 62.0, di)), fill(di - 62.0, px));"}),
    ("E. starburst", {IRIS_FILL:
        "eye = mix(eye, u_iris * (0.88 + 0.22 * smoothstep(-0.2, 1.0, sin(atan(p.y - ic.y, p.x - ic.x) * 22.0))"
        " * smoothstep(30.0, 44.0, di)), fill(di - 62.0, px));"}),
]

OUTLINES: list[tuple[str, dict[str, str]]] = [
    ("none", outline(-9.0, -9.0)),
    ("thin", outline(2.0, 1.75)),
    ("medium (today)", {}),
    ("bold", outline(7.0, 5.5)),
    ("extra bold", outline(11.0, 8.0)),
]

IRIS_COLORS = [("purple (today)", "#7a55e0"), ("green", "#3fbf4a"), ("orange", "#ff8a1f"),
               ("blue", "#2fa8e0"), ("pink-red", "#e0405a"), ("gold", "#f2c230"), ("teal", "#20b89a")]


# --- drawing ------------------------------------------------------------------------------
def with_shader(src: str):
    """Point the eye renderer at a temporary copy of the shader."""
    tmp = tempfile.TemporaryDirectory(prefix="mh-step7-")
    (Path(tmp.name) / "eye.frag").write_text(src)
    return tmp, mock.patch.object(eyes.render, "SHADER_DIR", Path(tmp.name))


def close_up(src: str, iris: str, software: bool, expression: str = "neutral",
             size: tuple[int, int] = CLOSE) -> pygame.Surface:
    theme = dataclasses.replace(load_theme("halloween"), iris_color=hex_color(iris))
    window = Window((0.0, 0.0, 0.0), (0.6, 0.8), 0, False, (0.5, 0.5), 0.94, 1.0, "oval")
    tmp, patch = with_shader(src)
    with tmp, patch:
        ctx, fbo = offscreen(size, software=software)
        r = EyeRenderer(ctx, size, window, theme, projector=False, target=fbo)
        state = EyeState((0.0, 2.0, 0.0), (1e6, 1e6), theme.blink_ms)
        state.look_at((0.6, 4.0, 1.0))
        state.set_expression(expression, ms=0)
        state.heard_from_brain()
        frame = None
        for _ in range(60):
            frame = state.update(1 / 60)
            state.heard_from_brain()
        r.draw(frame)
        img = pygame.image.frombytes(r.read_rgba(), size, "RGBA").copy()
        ctx.release()
    return img


def on_house(src: str, iris: str, software: bool, scratch: Path) -> pygame.Surface:
    layout = dataclasses.replace(load_layout(), iris_colors=[iris])
    windows = {s: load_window(s) for s in SIDES}
    tmp, patch = with_shader(src)
    with tmp, patch:
        render_png(scratch, layout, windows, load_theme("halloween"), HEIGHT, software=software,
                   dusk=DUSK, look=LOOK)
    img = pygame.image.load(str(scratch)).subsurface(CROP).copy()
    return pygame.transform.smoothscale(img, (int(CROP[2] * ZOOM), int(CROP[3] * ZOOM)))


def grid(rows: list[list[tuple[str, pygame.Surface]]], path: Path, title: str) -> None:
    """Rows of captioned tiles on a dark background; each row's tiles share one size."""
    font, big = pygame.font.Font(None, 28), pygame.font.Font(None, 36)
    pad, cap = 14, 34
    width = max(sum(t.get_width() + pad for _, t in row) + pad for row in rows)
    height = 50 + sum(row[0][1].get_height() + cap + pad for row in rows)
    out = pygame.Surface((width, height))
    out.fill((24, 24, 26))
    out.blit(big.render(title, True, (240, 236, 225)), (pad, 14))
    y = 50
    for row in rows:
        x = pad
        for label, tile in row:
            out.blit(tile, (x, y))
            out.blit(font.render(label, True, (225, 222, 214)), (x + 2, y + tile.get_height() + 8))
            x += tile.get_width() + pad
        y += row[0][1].get_height() + cap + pad
    pygame.image.save(out, str(path))


def sheet(name: str, title: str, options: list[tuple[str, str, str]], software: bool,
          expressions: tuple[str, ...] = ("neutral",)) -> None:
    """options: (label, shader source, iris color). Close-ups on top (a row per expression),
    the house below."""
    scratch = OUT / "_tmp.png"
    tops = [(f"{label}, {e}" if len(expressions) > 1 else label, close_up(src, iris, software, e))
            for e in expressions for label, src, iris in options]
    houses = [(label, on_house(src, iris, software, scratch)) for label, src, iris in options]
    scratch.unlink(missing_ok=True)
    per_row = 4 if len(options) > 5 else len(options)
    rows = [tops[i:i + len(options)] for i in range(0, len(tops), len(options))]
    rows += [houses[i:i + per_row] for i in range(0, len(houses), per_row)]
    grid(rows, OUT / name, title)
    print("wrote", OUT / name)


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--software", action="store_true")
    args = p.parse_args(argv)
    pygame.init()
    OUT.mkdir(parents=True, exist_ok=True)
    purple = IRIS_COLORS[0][1]
    sheet("01-iris-colors.png", "Iris colors, lids and ring the sketch's purple (today)",
          [(label, SHADER, c) for label, c in IRIS_COLORS], args.software, ("neutral", "happy"))
    sheet("02-iris-colors-matched.png", "Iris colors, lids and ring a darker shade of the iris",
          [(label.replace(" (today)", ""), patched(matched_colors()), c) for label, c in IRIS_COLORS],
          args.software, ("neutral", "happy"))
    sheet("03-iris-styles.png", "Iris styles (purple)",
          [(label, patched(ch), purple) for label, ch in IRIS_STYLES], args.software, ("neutral", "happy"))
    big = [(label, close_up(patched(ch), purple, args.software, e, (480, 640)))
           for e in ("neutral", "happy") for label, ch in IRIS_STYLES]
    grid([big[:5], big[5:]], OUT / "03b-iris-styles-large.png", "Iris styles, close up (purple)")
    sheet("04-outline-weight.png", "Outline weight: around the white and on the lid edges",
          [(label, patched(ch), purple) for label, ch in OUTLINES], args.software, ("neutral", "happy"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
