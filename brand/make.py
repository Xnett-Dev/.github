"""Draws Xnett's brand files: the mark, the avatar, the favicons, the logos, the profile banner and the product icons.

Text is set as outlines, so every file looks the same with or without the fonts installed. The fonts are JetBrains Mono
(the wordmark) and Inter (the tagline), both under the SIL Open Font License 1.1; pass the folder that holds their variable
latin files as fontsource ships them (jetbrains-mono-latin-wght-normal.woff2, inter-latin-wght-normal.woff2):

    python brand/make.py --fonts DIR            # writes the SVG files in brand/
    python brand/make.py --fonts DIR --check    # exit 1 when a file differs from what would be written
    node brand/render.mjs                       # draws the PNG files from the SVGs (needs Playwright)
    python brand/make.py --optimize             # makes the banner PNGs smaller (needs Pillow)

Needs fonttools, brotli and uharfbuzz.
"""
import argparse
import io
import math
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

BRAND = Path(__file__).resolve().parent

# The palette. Accents are used sparingly: blue for the mark, green for the cursor only.
BG = "#0A0A0A"      # Ops Center --background 0 0% 4%
SURFACE = "#121212"  # --card 0 0% 7%
BORDER = "#383838"   # --border-strong 0 0% 22%
TEXT = "#E9E9E7"     # --foreground 40 6% 91%
MUTED = "#A19F9B"    # --muted-foreground 40 3% 62%
BLUE = "#0DA2E7"     # --primary 199 89% 48%
BLUE_LIGHT = "#35B7F3"  # sky 199 89% 58%, the xnloom accent
GREEN = "#29BC5F"    # --status-ok 142 64% 45%
INK_LIGHT = "#0B0D12"      # text on light backgrounds
MUTED_LIGHT = "#55524D"

WORDMARK = ("Inter", 700, -0.035)  # family, weight, letter spacing in em: "xnett" in the text colour, ".dev" in blue
TAGLINE = "Engineering without boundaries."
AREAS = "Local-first AI \u00b7 Linux \u00b7 Infrastructure \u00b7 Open Source"


def n(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


class Face:
    def __init__(self, path: Path):
        font = TTFont(path)
        font.flavor = None
        raw = io.BytesIO()
        font.save(raw)
        self.tt = TTFont(io.BytesIO(raw.getvalue()))
        self.hb = hb.Font(hb.Face(raw.getvalue()))
        self.upem = self.tt["head"].unitsPerEm

    def text(self, words: str, size: float, weight: int, tracking: float = 0.0):
        """Outlines of `words` with the left end of the baseline at 0,0 (y downwards), and the ink box."""
        self.hb.set_variations({"wght": weight})
        buf = hb.Buffer()
        buf.add_str(words)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": True})
        glyphs = self.tt.getGlyphSet(location={"wght": weight})
        order = self.tt.getGlyphOrder()
        scale = size / self.upem
        pen, box = SVGPathPen(glyphs, ntos=n), BoundsPen(glyphs)
        x = 0.0
        infos, positions = buf.glyph_infos, buf.glyph_positions
        for i, (info, pos) in enumerate(zip(infos, positions)):
            at = (scale, 0, 0, -scale, (x + pos.x_offset) * scale, -pos.y_offset * scale)
            glyphs[order[info.codepoint]].draw(TransformPen(pen, at))
            glyphs[order[info.codepoint]].draw(TransformPen(box, at))
            x += pos.x_advance + (tracking * self.upem if i < len(infos) - 1 else 0)
        return pen.getCommands(), box.bounds


BLUE_DEEP = "#1E63F0"  # the deep end of the X, a blue (no purple)
BLUE_TOP = "#3CC3F5"   # the light end of the X


def glyph(uid: str = "xg") -> str:
    """The X: four rounded chevrons, two to each arm, a hair of background between them, in one blue gradient from the
    light top right to the deep bottom left. 512 x 512 space; ink box about 100..412."""
    c, w, g, length = 256.0, 58.0, 8.0, 158.0
    off = (w + g) / 2 * math.sqrt(2)
    k = length / math.sqrt(2)
    chevrons = (((c, c - off), (-1, -1), (1, -1)),   # top, V
                ((c, c + off), (-1, 1), (1, 1)),     # bottom, inverted V
                ((c - off, c), (-1, -1), (-1, 1)),   # left, >
                ((c + off, c), (1, -1), (1, 1)))     # right, <
    paths = []
    for (vx, vy), (ax, ay), (bx, by) in chevrons:
        paths.append(f'M{n(vx + ax * k)} {n(vy + ay * k)} {n(vx)} {n(vy)} {n(vx + bx * k)} {n(vy + by * k)}')
    return (f'<defs><linearGradient id="{uid}" gradientUnits="userSpaceOnUse" x1="412" y1="100" x2="100" y2="412">'
            f'<stop offset="0" stop-color="{BLUE_TOP}"/><stop offset=".5" stop-color="{BLUE}"/>'
            f'<stop offset="1" stop-color="{BLUE_DEEP}"/></linearGradient></defs>\n'
            f'<path d="{" ".join(paths)}" fill="none" stroke="url(#{uid})" stroke-width="{n(w)}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def tile(uid: str, x=24, y=24, size=464, rx=108, stroke=8) -> str:
    return (f'<defs><linearGradient id="{uid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#1C1C1C"/><stop offset="1" stop-color="#101010"/></linearGradient></defs>\n'
            f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{rx}" fill="url(#{uid})"'
            + (f' stroke="{BORDER}" stroke-width="{stroke}"' if stroke else "") + "/>")


def svg(width: float, height: float, body: str, label: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(width)} {n(height)}" width="{n(width)}" '
            f'height="{n(height)}" role="img" aria-label="{label}">\n{body}\n</svg>\n')


def mark_svg() -> str:
    return svg(512, 512, tile("xt") + "\n" + glyph(), "Xnett")


def avatar_svg() -> str:
    # Full bleed, for GitHub, which rounds the corners itself. The glyph keeps well inside the inscribed circle.
    return svg(512, 512, tile("xa", 0, 0, 512, 0, 0) + "\n" + glyph(), "Xnett")


def favicon_svg() -> str:
    # The tile fills the square and the glyph is a little larger, for 16 and 32 pixels.
    body = tile("xf", 0, 0, 512, 112, 0) + f'\n<g transform="translate(256 256) scale(1.12) translate(-256 -256)">{glyph()}</g>'
    return svg(512, 512, body, "Xnett")


def touch_svg() -> str:
    # Apple touch icon: full bleed, iOS rounds it.
    body = tile("xi", 0, 0, 512, 0, 0) + f'\n<g transform="translate(256 256) scale(0.9) translate(-256 -256)">{glyph()}</g>'
    return svg(512, 512, body, "Xnett")


def wordmark(face: "Face", size: float, ink: str, x: float, baseline: float) -> tuple[str, float]:
    """"xnett" in ink and ".dev" in blue, set as outlines; returns the paths and the width."""
    d1, (a0, _, a1, _) = face.text("xnett", size, WORDMARK[1], WORDMARK[2])
    d2, (b0, _, b1, _) = face.text(".dev", size, WORDMARK[1], WORDMARK[2])
    gap = size * 0.01
    out = (f'<path fill="{ink}" transform="translate({n(x - a0)} {n(baseline)})" d="{d1}"/>'
           f'<path fill="{BLUE}" transform="translate({n(x + (a1 - a0) + gap - b0)} {n(baseline)})" d="{d2}"/>')
    return out, (a1 - a0) + gap + (b1 - b0)


def logos(face: "Face") -> dict[str, str]:
    out = {}
    mh = 96
    _, (x0, y0, x1, y1) = face.text("xnett", 100, WORDMARK[1], WORDMARK[2])
    size = 100 * 0.62 * mh / (y1 - y0)
    _, (x0, y0, x1, y1) = face.text("xnett", size, WORDMARK[1], WORDMARK[2])
    gap = 0.26 * mh
    for name, ink in (("on-dark", TEXT), ("on-light", INK_LIGHT)):
        words, width = wordmark(face, size, ink, mh + gap, mh / 2 - (y0 + y1) / 2)
        body = f'<g transform="scale({mh / 512:.5f})">{glyph("xl")}</g>' + "\n" + words
        out[f"xnett-logo-{name}.svg"] = svg(mh + gap + width, mh, body, "xnett.dev")
    return out


def wave(W: float, H: float, color: str, peak: float) -> str:
    """Contour lines of dots along the bottom, strongest towards the right."""
    dots = []
    for k in range(11):
        for i in range(0, int(W) + 1, 10):
            x = i + (k % 2) * 5
            y = (H - 80 + k * 7 + 14 * math.sin(x / 190 + k * 0.32) + 6 * math.sin(x / 71 + k * 0.6)
                 - 10 * math.exp(-((x - 0.8 * W) / 220) ** 2))
            fade = (x / W) ** 1.6 * (1 - k / 12)
            o = peak * fade
            if o < 0.03 or y > H - 4:
                continue
            dots.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="1.35" fill-opacity="{o:.2f}"/>')
    return f'<g fill="{color}">' + "".join(dots) + "</g>"


def rays(W: float, color: str, peak: float) -> str:
    out = ['<defs>']
    lines = []
    for j, (x, length, width, o) in enumerate(((1090, 210, 1, 1), (1146, 290, 1.5, .8), (1196, 180, 1, .6),
                                                (1236, 260, 1, .9), (1278, 150, 2, .5))):
        x2, y2 = x - length * 0.62, length * 0.78
        out.append(f'<linearGradient id="r{j}" gradientUnits="userSpaceOnUse" x1="{x}" y1="0" x2="{n(x2)}" y2="{n(y2)}">'
                   f'<stop offset="0" stop-color="{color}" stop-opacity="0"/>'
                   f'<stop offset=".35" stop-color="{color}" stop-opacity="{peak * o:.3f}"/>'
                   f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>')
        lines.append(f'<path d="M{x} -2 L{n(x2)} {n(y2)}" stroke="url(#r{j})" stroke-width="{width}"/>')
    out.append('</defs>')
    return "".join(out) + "".join(lines)


def banner(mono: Face, inter: Face, light: bool) -> str:
    W, H = 1280, 400
    bg0, bg1 = ("#FAFAF9", "#F0EFED") if light else ("#0F0F0F", BG)
    ink, muted = (INK_LIGHT, MUTED_LIGHT) if light else (TEXT, MUTED)
    parts = [f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{bg0}"/>'
             f'<stop offset="1" stop-color="{bg1}"/></linearGradient>'
             f'<radialGradient id="glow" cx="200" cy="200" r="380" gradientUnits="userSpaceOnUse">'
             f'<stop offset="0" stop-color="{BLUE}" stop-opacity="{.10 if light else .07}"/>'
             f'<stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>'
             f'<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1">'
             f'<stop offset="0" stop-color="#FFFFFF" stop-opacity="{.75 if light else .08}"/>'
             f'<stop offset="1" stop-color="#FFFFFF" stop-opacity="{.35 if light else .02}"/></linearGradient>'
             f'<linearGradient id="rim" x1="0" y1="0" x2="0" y2="1">'
             f'<stop offset="0" stop-color="{"#A19F9B" if light else "#FFFFFF"}" stop-opacity="{.7 if light else .22}"/>'
             f'<stop offset="1" stop-color="{"#A19F9B" if light else "#FFFFFF"}" stop-opacity="{.3 if light else .06}"/>'
             f'</linearGradient>'
             f'<linearGradient id="tile" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1C1C1C"/>'
             f'<stop offset="1" stop-color="#101010"/></linearGradient>'
             f'<linearGradient id="div" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{muted}" stop-opacity="0"/>'
             f'<stop offset=".5" stop-color="{muted}" stop-opacity="{.3 if light else .7}"/><stop offset="1" stop-color="{muted}" '
             f'stop-opacity="0"/></linearGradient></defs>',
             f'<rect width="{W}" height="{H}" fill="url(#bg)"/>',
             f'<rect width="{W}" height="{H}" fill="url(#glow)"/>',
             rays(W, BLUE_LIGHT if not light else BLUE, .35 if not light else .22),
             wave(W, H, BLUE_LIGHT if not light else BLUE, .55 if not light else .45)]
    # Mark and wordmark on one line, the slogan under it and the areas under that, all centred.
    ms = 136
    _, (x0, y0, x1, y1) = inter.text("xnett", 100, WORDMARK[1], WORDMARK[2])
    size = 100 * 0.62 * 112 / (y1 - y0)
    _, (x0, y0, x1, y1) = inter.text("xnett", size, WORDMARK[1], WORDMARK[2])
    _, width = wordmark(inter, size, ink, 0, 0)
    gap = 22
    left = (W - (ms + gap + width)) / 2
    top = 66
    parts.append(f'<g transform="translate({n(left)} {top}) scale({ms / 512:.5f})">{glyph("xb")}</g>')
    words, _ = wordmark(inter, size, ink, left + ms + gap, top + ms / 2 - (y0 + y1) / 2)
    parts.append(words)
    d, (x0, y0, x1, y1) = inter.text(TAGLINE, 46, 700, -0.015)
    parts.append(f'<path fill="{ink}" transform="translate({n((W - (x1 - x0)) / 2 - x0)} 262)" d="{d}"/>')
    d, (x0, y0, x1, y1) = inter.text(AREAS, 24, 400, 0)
    parts.append(f'<path fill="{muted}" transform="translate({n((W - (x1 - x0)) / 2 - x0)} 312)" d="{d}"/>')
    return svg(W, H, "\n".join(parts), "xnett.dev: " + TAGLINE)


# xnloom's own mark colours (dark to light) -> Ops Center: primary 199 89% 30/38/48%, sky 199 89% 58%
OPS_BLUES = {"#0530c8": "#085A82", "#0636d8": "#0A6A99", "#0a3fc4": "#085A82", "#0b46ee": "#0B7DB5", "#0b50e8": "#0B7DB5",
             "#0a55ea": "#0C8CCB", "#1150f0": "#0C8CCB", "#19a9ff": "#0DA2E7", "#1cb4ff": "#22ADEE", "#22a6ff": "#0DA2E7",
             "#2b86ff": "#0C96D9", "#1cc4ff": "#35B7F3"}
AMBER = "#F59E0B"   # Ops Center --status-warning 38 92% 50%

def icons() -> dict[str, str]:
    """Product icons, 48 x 48, shown at 24: the same tile, each product's own symbol."""
    def tile48(uid):
        return (f'<defs><linearGradient id="{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1C1C1C"/>'
                f'<stop offset="1" stop-color="#101010"/></linearGradient></defs>'
                f'<rect x="1" y="1" width="46" height="46" rx="11" fill="url(#{uid})" stroke="{BORDER}" stroke-width="2"/>')
    out = {}
    xnloom = (BRAND / "xnloom-mark.svg").read_text().split("\n", 1)[1].rsplit("</svg>", 1)[0]
    # In the colours of the Ops Center interface: the mark's dark-to-light blues become Ops Center's sky ramp.
    for dark, ops in OPS_BLUES.items():
        xnloom = xnloom.replace(dark, ops)
    out["xnloom.svg"] = svg(48, 48, tile48("t") + f'<g transform="translate(10 10.56) scale(.28)">{xnloom}</g>', "xnloom")
    # Model profiles: three sliders, set differently.
    sliders = "".join(f'<path d="M12 {y}H36" stroke="{BORDER}" stroke-width="3" stroke-linecap="round"/>'
                      f'<path d="M12 {y}H{k}" stroke="{BLUE}" stroke-width="3" stroke-linecap="round"/>'
                      f'<circle cx="{k}" cy="{y}" r="4" fill="{BLUE_LIGHT}"/>'
                      for y, k in ((15, 28), (24, 18), (33, 31)))
    out["xnloom-model-profiles.svg"] = svg(48, 48, tile48("t") + sliders, "xnloom model profiles")
    # Skills: a procedure, steps linked in order, the last one done.
    steps = (f'<path d="M16 14V34" stroke="{BLUE}" stroke-width="3" stroke-linecap="round"/>'
             f'<g fill="{BLUE_LIGHT}"><circle cx="16" cy="14" r="4"/><circle cx="16" cy="24" r="4"/></g>'
             f'<circle cx="16" cy="34" r="4" fill="{GREEN}"/>'
             f'<g stroke="{MUTED}" stroke-width="3" stroke-linecap="round"><path d="M25 14H35"/><path d="M25 24H32"/>'
             f'<path d="M25 34H34"/></g>')
    out["xnloom-skills.svg"] = svg(48, 48, tile48("t") + steps, "xnloom skills")
    # LayerSmith keeps its own identity: its mark (MIT, from its repository) on the same tile.
    layersmith = (f'<g transform="translate(9 9) scale(.9375)"><path d="M1 6.5H31V13.5H14Z" fill="{BLUE_LIGHT}"/>'
                  f'<path d="M12 15.5H26V21.5H12Z" fill="{BLUE}"/><path d="M8 23.5H30L31.5 30.5H6.5Z" fill="#0B7DB5"/>'
                  f'<path d="M22 0 23 2.5 25.5 3.5 23 4.5 22 7 21 4.5 18.5 3.5 21 2.5Z" fill="{AMBER}"/></g>')
    out["layersmith.svg"] = svg(48, 48, tile48("t") + layersmith, "LayerSmith")
    return {f"icons/{k}": v for k, v in out.items()}


def files(fonts: Path) -> dict[str, str]:
    mono = Face(fonts / "jetbrains-mono-latin-wght-normal.woff2")
    inter = Face(fonts / "inter-latin-wght-normal.woff2")
    out = {"xnett-mark.svg": mark_svg(), "xnett-avatar.svg": avatar_svg(), "favicon.svg": favicon_svg(),
           "apple-touch-icon.svg": touch_svg(), "xnett-banner.svg": banner(mono, inter, False),
           "xnett-banner-light.svg": banner(mono, inter, True)}
    out.update(logos(inter))
    out.update(icons())
    return out


def optimize() -> None:
    """Reduce the banner PNGs to 256 colours (dithered), which keeps them small enough for a profile page."""
    from PIL import Image
    for name in ("xnett-banner.png", "xnett-banner-light.png"):
        image = Image.open(BRAND / name).convert("RGB")
        image.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(
            BRAND / name, optimize=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", type=Path)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--optimize", action="store_true", help="after render.mjs: make the banner PNGs smaller (Pillow)")
    a = ap.parse_args()
    if a.optimize:
        optimize()
        sys.exit()
    if not a.fonts:
        ap.error("--fonts is needed")
    differ = []
    for rel, text in files(a.fonts).items():
        path = BRAND / rel
        if a.check:
            if not path.exists() or path.read_text() != text:
                differ.append(rel)
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_text(text)
    if differ:
        sys.exit("brand files differ from brand/make.py: " + ", ".join(differ))
