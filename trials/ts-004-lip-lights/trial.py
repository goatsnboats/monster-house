"""TS-004 lip trial: the same voice line on the house preview, as LED lips or as the
Hue porch bulb's glow, so the owner can decide Part B by watching.

    .venv/bin/python trials/ts-004-lip-lights/trial.py clips     # the clips and figures for the report
    .venv/bin/python trials/ts-004-lip-lights/trial.py live      # a window; v switches the look

Throwaway trial code (trade-study skill): it imports sim/ and eyes/, and nothing
outside trials/ts-004-lip-lights/ imports it.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))

import moderngl  # noqa: E402
import pygame  # noqa: E402

import lip_track as track  # noqa: E402
import looks  # noqa: E402
from eyes.config import load_theme, load_window  # noqa: E402
from eyes.render import GL_REQUIRE, offscreen  # noqa: E402
from eyes.state import EyeState  # noqa: E402
from sim.house_layout import SIDES, load_layout  # noqa: E402
from sim.house_preview import FRAG_PHOTO, VERT_CLIP, Preview, _hex, view_size  # noqa: E402

RESULTS = REPO / "docs" / "trades" / "results" / "TS-004"
HUE_BULB = (778.0, 1022.0)       # the porch sconce right of the door, photo px (read from the photo)
CROP = (330, 560, 1340, 1300)    # photo px: both windows down to the railing
KID = (0.8, 4.0, 1.0)            # where the eyes look: a kid on the walk (house m)

LOOKS = {
    "led-straight": "LED lips, straight",
    "led-smile": "LED lips, curved smile",
    "hue-follow": "Hue glow, follows the voice",
    "hue-steady": "Hue glow, steady while talking",
}

assert "u_dim" in FRAG_PHOTO   # this trial's photo shader replaces the preview's, same uniforms plus the bulb

FRAG_PHOTO_HUE = """#version 300 es
precision highp float;
in vec2 v_photo;
out vec4 color;
uniform sampler2D u_tex;
uniform vec2 u_photo;
uniform float u_dim;
uniform vec2 u_hue_pos;         // the porch bulb, photo px
uniform float u_hue;            // its brightness 0..1, or -1: as in the photo
void main() {
    vec3 rgb = texture(u_tex, v_photo / u_photo).rgb * u_dim;
    if (u_hue >= 0.0) {
        float d = length(v_photo - u_hue_pos);
        float near = exp(-d * d / (2.0 * 300.0 * 300.0));
        rgb *= 1.0 + (u_hue * 1.6 - 0.6) * near;   // the photo's porch wash is the bulb at about 0.4
    }
    color = vec4(rgb, 1.0);
}
"""

FRAG_LIPS = """#version 300 es
precision highp float;
in vec2 v_photo;
out vec4 color;
uniform vec2 u_lips[16];        // two lips, 8 points each (photo px)
uniform int u_lip_n[2];
uniform float u_cum[16];        // each point's distance along its lip, 0..1
uniform float u_prof[96];       // brightness along each lip, 48 samples each
uniform vec3 u_lip_color;
uniform float u_lips_on;
uniform vec2 u_hue_pos;
uniform float u_hue;            // the bulb's own glow, 0..1 (0: not drawn)
uniform vec3 u_hue_color;
float prof(int l, float s) {
    float x = clamp(s * 48.0 - 0.5, 0.0, 47.0);
    int i = int(floor(x));
    int j = min(i + 1, 47);
    return mix(u_prof[l * 48 + i], u_prof[l * 48 + j], x - float(i));
}
void main() {
    vec3 rgb = vec3(0.0);
    for (int l = 0; l < 2; l++) {
        float d = 1e6;
        float s = 0.0;
        for (int i = 0; i < 7; i++) {
            if (i + 1 >= u_lip_n[l]) break;
            vec2 a = u_lips[l * 8 + i];
            vec2 ab = u_lips[l * 8 + i + 1] - a;
            float t = clamp(dot(v_photo - a, ab) / max(dot(ab, ab), 1e-6), 0.0, 1.0);
            float di = length(v_photo - a - ab * t);
            if (di < d) { d = di; s = mix(u_cum[l * 8 + i], u_cum[l * 8 + i + 1], t); }
        }
        float glow = smoothstep(7.0, 3.0, d) + 0.55 * exp(-d * d / (2.0 * 28.0 * 28.0));
        rgb += u_lips_on * u_lip_color * glow * prof(l, s);
    }
    float h = length(v_photo - u_hue_pos);
    rgb += u_hue_color * u_hue * (1.2 * exp(-h * h / (2.0 * 14.0 * 14.0)) + 0.5 * exp(-h * h / (2.0 * 60.0 * 60.0)));
    color = vec4(rgb, 0.0);         // premultiplied, alpha 0: the glow adds
}
"""


def curve(x0: float, x1: float, y: float, dip: float, n: int = 7) -> list[tuple[float, float]]:
    """n points from x0 to x1 at height y, sagging by `dip` px in the middle (a smile).
    The same curve as Step 5's mouth figure (tools/results/stage_0_step_5.py)."""
    return [(x0 + (x1 - x0) * i / (n - 1), y + dip * math.sin(math.pi * i / (n - 1))) for i in range(n)]


def smile(lips: dict) -> dict:
    """Step 5's "both lips curved" mouth, from the layout's straight lips."""
    (ux0, uy), (ux1, _) = lips["upper"][0], lips["upper"][-1]
    (lx0, ly), (lx1, _) = lips["lower"][0], lips["lower"][-1]
    return {"upper": curve(ux0, ux1, uy, 45), "lower": curve(lx0, lx1, ly, 110)}


def along(pts: list[tuple[float, float]]) -> list[float]:
    """Each point's distance along the line, as a fraction of its length."""
    d = [0.0]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        d.append(d[-1] + math.hypot(bx - ax, by - ay))
    return [x / d[-1] if d[-1] else 0.0 for x in d]


class LipPreview(Preview):
    """The house preview with this trial's lips and porch bulb instead of the plain line."""

    def __init__(self, ctx, target, view, layout, windows, theme, look: str) -> None:
        super().__init__(ctx, target, view, layout, windows, theme)
        self.p_photo = ctx.program(vertex_shader=VERT_CLIP, fragment_shader=FRAG_PHOTO_HUE)
        self.p_photo["u_photo"].value = self.photo_size
        self.p_photo["u_hue_pos"].value = HUE_BULB
        self.vao_photo = ctx.vertex_array(self.p_photo, [(self.full, "2f", "pos")])
        self.p_lips = ctx.program(vertex_shader=VERT_CLIP, fragment_shader=FRAG_LIPS)
        self.p_lips["u_photo"].value = self.photo_size
        self.vao_lips = ctx.vertex_array(self.p_lips, [(self.full, "2f", "pos")])
        self.handles_on = False
        self.straight = {k: list(v) for k, v in layout.lips.items()}
        self.profiles = ([0.0] * looks.PROFILE_SAMPLES, [0.0] * looks.PROFILE_SAMPLES)
        self.hue = -1.0
        self.set_look(look)

    def set_look(self, look: str) -> None:
        self.look = look
        self.layout.lips = smile(self.straight) if look == "led-smile" else dict(self.straight)
        self.lips_on = look.startswith("led")

    def draw(self, frames: dict) -> None:
        self.p_photo["u_hue"].value = self.hue if not self.lips_on else -1.0
        super().draw(frames)

    def _overlay(self) -> None:                       # replaces the preview's lips and handles
        flat, counts, cum = [], [], []
        for name in ("upper", "lower"):
            pts = self.layout.lips[name][:8]
            counts.append(len(pts))
            flat += pts + [(0.0, 0.0)] * (8 - len(pts))
            cum += along(pts) + [1.0] * (8 - len(pts))
        p = self.p_lips
        p["u_lips"].value = flat
        p["u_lip_n"].value = counts
        p["u_cum"].value = cum
        p["u_prof"].value = list(self.profiles[0]) + list(self.profiles[1])
        p["u_lip_color"].value = _hex(self.layout.lip_color)
        p["u_lips_on"].value = 1.0 if self.lips_on else 0.0
        p["u_hue_pos"].value = HUE_BULB
        p["u_hue"].value = 0.0 if self.lips_on else max(0.0, self.hue)
        p["u_hue_color"].value = _hex(self.layout.lip_color)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        self.vao_lips.render(moderngl.TRIANGLE_STRIP)
        self.ctx.disable(moderngl.BLEND)


class Scene:
    """The eyes, the lips and the bulb over the 11-second scene (lip_track.py)."""

    EYE_EVENTS = [(0.0, "asleep", 0), (track.WAKE_AT, "sleepy", 400), (track.WAKE_AT + 0.5, "happy", 400)]
    BLINKS = [5.6, 9.2]

    def __init__(self, windows, theme) -> None:
        self.states = {s: EyeState(windows[s].position_m, (1e6, 1e6), theme.blink_ms) for s in SIDES}
        for st in self.states.values():
            st.look_at(KID)
        self.t = 0.0
        self.done: set = set()
        self.bulbs = {style: looks.HueBulb(style) for style in ("follow", "steady")}
        for b in self.bulbs.values():
            b.run(track.SCENE_SECONDS + 1)

    def step(self, dt: float) -> dict:
        self.t += dt
        for when, name, ms in self.EYE_EVENTS:
            if when <= self.t and ("e", when) not in self.done:
                self.done.add(("e", when))
                for st in self.states.values():
                    st.set_expression(name, ms)
        for when in self.BLINKS:
            if when <= self.t and ("b", when) not in self.done:
                self.done.add(("b", when))
                for st in self.states.values():
                    st.blink()
        frames = {}
        for s, st in self.states.items():
            st.heard_from_brain()
            frames[s] = st.update(dt)
        return frames

    def apply(self, preview: LipPreview) -> str:
        """Set the preview's lips or bulb for the scene's time; returns a short label."""
        if preview.look.startswith("led"):
            up, low, label = looks.led_profiles(self.t)
            preview.profiles = (up, low)
            return label
        bulb = self.bulbs["follow" if preview.look == "hue-follow" else "steady"]
        preview.hue = bulb.level_at(self.t)
        return f"bulb {preview.hue * 100:3.0f}%"


# ── Clips for the report ──────────────────────────────────────────────────────────────

PANEL_W = 540


def grab(fbo: moderngl.Framebuffer, view: tuple[int, int], scale: float) -> pygame.Surface:
    """The crop of the house, PANEL_W wide."""
    surf = pygame.image.frombuffer(fbo.read(components=3), view, "RGB")
    surf = pygame.transform.flip(surf, False, True)
    x0, y0, x1, y1 = (round(v * scale) for v in CROP)
    part = surf.subsurface((x0, y0, x1 - x0, y1 - y0))
    return pygame.transform.smoothscale(part, (PANEL_W, round(PANEL_W * (y1 - y0) / (x1 - x0)) // 2 * 2))


def label(surf: pygame.Surface, text: str, font, where: str = "top") -> None:
    img = font.render(text, True, (255, 255, 255))
    y = 6 if where == "top" else surf.get_height() - img.get_height() - 6
    band = pygame.Surface((img.get_width() + 12, img.get_height() + 4), pygame.SRCALPHA)
    band.fill((0, 0, 0, 150))
    surf.blit(band, (6, y - 2))
    surf.blit(img, (12, y))


def make_clip(name: str, panels: list[str], cols: int, ctx, view, layout, windows, theme, fps: int, scale: float,
              font, small) -> dict:
    """Render the scene for each look in `panels` into one MP4 (and a GIF)."""
    previews = []
    for look in panels:
        fbo = ctx.simple_framebuffer(view)
        previews.append(LipPreview(ctx, fbo, view, load_layout(), windows, theme, look))   # own copy: looks move the lips
        previews[-1].dusk = 1
    scene = Scene(windows, theme)
    n_frames = round(track.SCENE_SECONDS * fps)
    first = None
    out = RESULTS / "clips" / f"{name}.mp4"
    silent = out.with_name(f"{name}-silent.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    proc = None
    for i in range(n_frames):
        frames = scene.step(1 / fps)
        tiles = []
        for pv in previews:
            text = scene.apply(pv)
            pv.draw(frames)
            tile = grab(pv.target, view, scale)
            label(tile, LOOKS[pv.look], font)
            label(tile, text, small, "bottom")
            tiles.append(tile)
        tw, th = tiles[0].get_size()
        rows = math.ceil(len(tiles) / cols)
        bar_h = 34
        sheet = pygame.Surface((tw * cols, th * rows + bar_h))
        sheet.fill((12, 12, 16))
        for k, tile in enumerate(tiles):
            sheet.blit(tile, ((k % cols) * tw, (k // cols) * th))
        y = th * rows
        pygame.draw.rect(sheet, (90, 70, 130), (0, y, round(sheet.get_width() * scene.t / track.SCENE_SECONDS), 4))
        sheet.blit(small.render(f"{scene.t:4.1f} s  {track.scene_label(scene.t)}", True, (230, 230, 230)), (10, y + 9))
        if proc is None:
            first = sheet.get_size()
            proc = subprocess.Popen(
                ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{first[0]}x{first[1]}",
                 "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23",
                 "-movflags", "+faststart", str(silent)], stdin=subprocess.PIPE)
        proc.stdin.write(pygame.image.tobytes(sheet, "RGB"))
        if i == round(5.9 * fps):                     # a still mid-line, for the report
            pygame.image.save(sheet, str(RESULTS / "figures" / f"{name}-still.png"))
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit(f"ffmpeg failed for {out}")
    gif = out.with_suffix(".gif")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(silent), "-vf",
                    "fps=12,scale=540:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
                    str(gif)], check=True)
    for pv in previews:
        pv.target.release()
    clips = {}
    for voice, suffix in (("natural", ""), ("lower", "-lower")):
        wav = RESULTS / "audio" / f"line-{voice}.wav"
        if not wav.exists():
            raise SystemExit(f"{wav} is missing: run voice.py first")
        dest = out.with_name(f"{name}{suffix}.mp4")
        add_voice(silent, wav, dest)
        clips[voice] = {"file": dest.name, "bytes": dest.stat().st_size}
    silent.unlink()
    return {"clips": clips, "gif": gif.name, "size_px": list(first), "frames": n_frames, "fps": fps,
            "gif_bytes": gif.stat().st_size}


def add_voice(video: Path, wav: Path, out: Path) -> None:
    """The silent clip with the voice line starting at LINE_AT, as FPP would start it."""
    ms = round(track.LINE_AT * 1000)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(video), "-i", str(wav), "-filter_complex",
                    f"[1:a]adelay={ms}:all=1,apad[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", str(out)], check=True)


def shape_figure(ctx, view, layout, windows, theme, scale: float, font) -> None:
    """Every mouth shape on the straight and the curved lips (figure 01)."""
    names = list(track.SHAPES)
    fbo = ctx.simple_framebuffer(view)
    pv = LipPreview(ctx, fbo, view, load_layout(), windows, theme, "led-straight")
    pv.dusk = 2
    frames = Scene(windows, theme).step(1 / 60)
    x0, y0, x1, y1 = (round(v * scale) for v in (380, 860, 1290, 1300))
    tile_w = 360
    tile_h = round(tile_w * (y1 - y0) / (x1 - x0))
    sheet = pygame.Surface((tile_w * 5, tile_h * 4))
    for row, look in enumerate(("led-straight", "led-smile")):
        pv.set_look(look)
        for k, name in enumerate(names):
            s = track.SHAPES[name]
            pv.profiles = (looks.span_profile(s.upper_span, s.upper_level),
                           looks.span_profile(s.lower_span, s.lower_level, s.lower_middle))
            pv.draw(frames)
            surf = pygame.transform.flip(pygame.image.frombuffer(fbo.read(components=3), view, "RGB"), False, True)
            tile = pygame.transform.smoothscale(surf.subsurface((x0, y0, x1 - x0, y1 - y0)), (tile_w, tile_h))
            label(tile, f"{name}{'' if row == 0 else ' (smile)'}", font)
            sheet.blit(tile, ((k % 5) * tile_w, (row * 2 + k // 5) * tile_h))
    pygame.image.save(sheet, str(RESULTS / "figures" / "01-mouth-shapes.png"))
    fbo.release()


def hue_log() -> dict:
    """The Hue model's commands, and what they can and can't show (logs/ and results.json)."""
    out = {}
    logs = RESULTS / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    for style in ("follow", "steady"):
        bulb = looks.HueBulb(style)
        bulb.run(track.SCENE_SECONDS)
        with open(logs / f"hue-{style}-commands.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["sent_s", "arrives_s", "from", "to"])
            for k, (arr, a, b) in enumerate(bulb.commands):
                w.writerow([f"{k / bulb.rate_hz:.2f}", f"{arr:.3f}", f"{a:.3f}", f"{b:.3f}"])
        during = [c for c in bulb.commands if track.talking(c[0] - bulb.latency_s)]
        out[style] = {"commands_total": len(bulb.commands), "commands_during_line": len(during),
                      "rate_hz": bulb.rate_hz, "latency_s": bulb.latency_s, "transition_s": bulb.transition_s}
    # How many of the line's mouth shapes fall between two commands at 10 a second
    starts = [s for s, _ in track.LINE] + [track.LINE_SECONDS]
    shapes = list(zip(starts, starts[1:], (n for _, n in track.LINE)))
    period = 1 / looks.HueBulb().rate_hz
    short = [n for a, b, n in shapes if b - a < period - 1e-9]       # over before the next command could go
    lens = [b - a for a, b, _ in shapes]
    frame_starts = [k * track.FRAME_S for k in range(round(track.LINE_SECONDS / track.FRAME_S))]
    unseen = [(a, n) for a, b, n in shapes if not any(a - 1e-9 <= f < b - 1e-9 for f in frame_starts)]
    out["line"] = {"text": track.LINE_TEXT, "seconds": track.LINE_SECONDS, "shapes": len(shapes),
                   "shape_changes_per_s": round(len(shapes) / track.LINE_SECONDS, 1),
                   "shortest_shape_s": round(min(lens), 3), "median_shape_s": round(sorted(lens)[len(lens) // 2], 3),
                   "lip_frame_s": track.FRAME_S,
                   "hue_command_gap_s": period,
                   "shapes_shorter_than_command_gap": len(short),
                   "shapes_no_lip_frame_shows": [f"{n} at {a:.2f} s" for a, n in unseen]}
    return out


def cmd_clips(args) -> int:
    pygame.font.init()
    layout = load_layout()
    windows = {s: load_window(s) for s in SIDES}
    theme = load_theme("halloween")
    height = 1600
    view = view_size(pygame.image.load(str(layout.photo)).get_size(), height)
    scale = height / pygame.image.load(str(layout.photo)).get_height()
    ctx, _ = offscreen((16, 16), software=args.software)
    font, small = pygame.font.Font(None, 30), pygame.font.Font(None, 24)
    (RESULTS / "figures").mkdir(parents=True, exist_ok=True)
    started = time.time()
    shape_figure(ctx, view, layout, windows, theme, scale, font)
    results = {"date": time.strftime("%Y-%m-%d"), "renderer": ctx.info["GL_RENDERER"], "clips": []}
    for name, panels, cols in (("01-led-lips", ["led-straight", "led-smile"], 2),
                               ("02-hue-glow", ["hue-follow", "hue-steady"], 2),
                               ("03-all-four", list(LOOKS), 2)):
        if args.only and name not in args.only:
            continue
        print(f"rendering {name} ...", flush=True)
        results["clips"].append(make_clip(name, panels, cols, ctx, view, layout, windows, theme, args.fps, scale,
                                          font, small))
    results["hue"] = hue_log()
    results["render_seconds"] = round(time.time() - started, 1)
    (RESULTS / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))
    return 0


# ── A window to watch it live ─────────────────────────────────────────────────────────

def cmd_live(args) -> int:
    layout = load_layout()
    windows = {s: load_window(s) for s in SIDES}
    theme = load_theme("halloween")
    pygame.init()
    view = view_size(pygame.image.load(str(layout.photo)).get_size(), args.height)
    pygame.display.set_mode(view, pygame.OPENGL | pygame.DOUBLEBUF, vsync=1)
    ctx = moderngl.create_context(require=GL_REQUIRE)
    names = list(LOOKS)
    pv = LipPreview(ctx, ctx.screen, view, layout, windows, theme, args.look)
    pv.dusk = 1
    scene = Scene(windows, theme)
    last = time.perf_counter()
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                return 0
            if e.type == pygame.KEYDOWN and e.key == pygame.K_v:
                pv.set_look(names[(names.index(pv.look) + 1) % len(names)])
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_d:
                pv.dusk = (pv.dusk + 1) % 3
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                scene = Scene(windows, theme)
        now = time.perf_counter()
        dt, last = now - last, now
        if scene.t + dt >= track.SCENE_SECONDS:
            scene = Scene(windows, theme)              # loop the scene
        frames = scene.step(dt)
        text = scene.apply(pv)
        pv.draw(frames)
        pygame.display.set_caption(f"TS-004 trial: {LOOKS[pv.look]} · {text} · {track.scene_label(scene.t)}"
                                   "  (v look, Space replay, d dusk, Esc quit)")
        pygame.display.flip()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="trial.py", description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("clips", help="render the report's clips, figures and logs into docs/trades/results/TS-004/")
    c.add_argument("--fps", type=int, default=30)
    c.add_argument("--software", action="store_true", help="no GPU (Mesa llvmpipe); slow")
    c.add_argument("--only", nargs="*", help="clip names to render (default: all)")
    lv = sub.add_parser("live", help="a window at the desktop")
    lv.add_argument("--look", choices=list(LOOKS), default="led-straight")
    lv.add_argument("--height", type=int, default=1000)
    args = p.parse_args(argv)
    return cmd_clips(args) if args.cmd == "clips" else cmd_live(args)


if __name__ == "__main__":
    raise SystemExit(main())
