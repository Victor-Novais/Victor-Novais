"""Shared design tokens and SVG helpers (stdlib only).

Tokens come from novais.dev.br (src/index.css). Keep this file as the single
source of truth for colors, fonts and the pixel "N".
"""
from __future__ import annotations

import base64
import hashlib
import pathlib
import re
import urllib.parse
import urllib.request
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent

THEMES = {
    "light": {
        "bg": "#F2F1EC",       # paper
        "surface": "#E9E7E1",  # between paper and paper-2
        "line": "#D6D4CC",     # line
        "ink": "#121212",      # ink
        "muted": "#4F4F4A",    # ink-muted
        "faint": "#6B6A64",    # ink-faint (a bit darker for AA on paper)
        "go": "#16C071",       # go
        "go_text": "#02743E",  # go-ink: accent for text on light
        "on_go": "#121212",
    },
    "dark": {
        "bg": "#121212",       # night
        "surface": "#1C1C1C",  # night-2
        "line": "#333333",     # line-night
        "ink": "#F2F1EC",      # on-night
        "muted": "#B8B5AD",    # on-night-muted
        "faint": "#8C8981",
        "go": "#16C071",
        "go_text": "#3EE08F",  # go-light: accent for text on dark
        "on_go": "#121212",
    },
}

SANS = "'Bricolage Grotesque', ui-sans-serif, system-ui, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, monospace"
MONO_ADVANCE = 0.6  # JetBrains Mono advance width in em

# Pixel "N" from the site's logo: 5x5 grid, (col, row). The last one is the green pixel.
N_PIXELS = [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 1), (2, 2), (3, 3),
            (4, 1), (4, 2), (4, 3), (4, 4)]
N_GO = (4, 0)

CACHE = ROOT / "build" / ".cache"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")


def esc(s: str) -> str:
    return escape(s, {'"': "&quot;"})


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def gfont(family: str, text: str) -> bytes:
    """Return a woff2 subset of a Google Font containing only `text` glyphs.

    `family` is the css2 spec, e.g. "Bricolage+Grotesque:wght@400..800".
    Results are cached in build/.cache so rebuilds are offline.
    """
    chars = "".join(sorted(set(text + " ")))
    key = hashlib.sha1((family + chars).encode()).hexdigest()[:16]
    cached = CACHE / f"{key}.woff2"
    if cached.exists():
        return cached.read_bytes()
    q = urllib.parse.urlencode({"family": family, "text": chars, "display": "block"}, safe=":@;.,+")
    css = _get(f"https://fonts.googleapis.com/css2?{q}").decode()
    urls = re.findall(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", css)
    if not urls:
        raise RuntimeError(f"no font url for {family}: {css[:200]}")
    data = _get(urls[0])
    CACHE.mkdir(parents=True, exist_ok=True)
    cached.write_bytes(data)
    return data


def font_face(name: str, woff2: bytes, weight: str = "100 900") -> str:
    b64 = base64.b64encode(woff2).decode()
    return (f"@font-face{{font-family:'{name}';font-weight:{weight};font-style:normal;"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}")


def fonts_css(sans_text: str = "", mono_text: str = "") -> str:
    out = []
    if sans_text:
        out.append(font_face("Bricolage Grotesque",
                             gfont("Bricolage+Grotesque:opsz,wght@12..96,400..800", sans_text), "400 800"))
    if mono_text:
        out.append(font_face("JetBrains Mono",
                             gfont("JetBrains+Mono:wght@400..700", mono_text), "400 700"))
    return "".join(out)


def svg_doc(w: int, h: int, title: str, css: str, body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
            f"<title>{esc(title)}</title><style>{css}</style>{body}</svg>\n")


def pixel_n(x: float, y: float, step: float, *, cls: str = "px", delay0: float = 0.0,
            stagger: float = 0.07, ink: str = "currentColor", go: str = "#16C071") -> str:
    """The site's pixel N. Pixels pop in one by one; the green one lands last."""
    size = step * 0.92
    rx = step * 0.11
    parts = []
    for i, (c, r) in enumerate(N_PIXELS):
        parts.append(f'<rect class="{cls}" x="{x + c * step:.2f}" y="{y + r * step:.2f}" '
                     f'width="{size:.2f}" height="{size:.2f}" rx="{rx:.2f}" fill="{ink}" '
                     f'style="animation-delay:{delay0 + i * stagger:.2f}s"/>')
    c, r = N_GO
    d = delay0 + (len(N_PIXELS) + 1) * stagger
    parts.append(f'<rect class="{cls} go" x="{x + c * step:.2f}" y="{y + r * step:.2f}" '
                 f'width="{size:.2f}" height="{size:.2f}" rx="{rx:.2f}" fill="{go}" '
                 f'style="animation-delay:{d:.2f}s"/>')
    return "".join(parts)


CYCLE = 10  # seconds: build up, hold, fade out, repeat

PIXEL_CSS = (
    # Looping sequence. Every element runs the same 10s cycle shifted by its own
    # animation-delay, so the stagger repeats: pieces pop in one by one, hold,
    # then leave in the same order. Strong ease-out, never from (near) zero scale.
    f".px{{transform-box:fill-box;transform-origin:center;"
    f"animation:pop {CYCLE}s cubic-bezier(.23,1,.32,1) infinite both}}"
    "@keyframes pop{0%{opacity:0;transform:scale(.6)}5%,84%{opacity:1;transform:scale(1)}"
    "92%,100%{opacity:0;transform:scale(.9)}}"
    # Terminal output: lines print one after another, then clear.
    f".line{{animation:line {CYCLE}s cubic-bezier(.23,1,.32,1) infinite both}}"
    "@keyframes line{0%{opacity:0;transform:translateY(4px)}4%,84%{opacity:1;transform:translateY(0)}"
    "92%,100%{opacity:0;transform:translateY(-2px)}}"
    # Reduced motion: one short fade, no movement, no loops.
    "@media (prefers-reduced-motion:reduce){.px,.up,.line{animation:fade .2s ease both!important}"
    ".cur{animation:none!important}}"
    "@keyframes fade{from{opacity:0}}"
)


def webp_size(data: bytes) -> tuple[int, int]:
    """Read width/height from a WebP header (VP8, VP8L, VP8X)."""
    chunk = data[12:16]
    if chunk == b"VP8X":
        w = int.from_bytes(data[24:27], "little") + 1
        h = int.from_bytes(data[27:30], "little") + 1
        return w, h
    if chunk == b"VP8L":
        b = int.from_bytes(data[21:25], "little")
        return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
    if chunk == b"VP8 ":
        w = int.from_bytes(data[26:28], "little") & 0x3FFF
        h = int.from_bytes(data[28:30], "little") & 0x3FFF
        return w, h
    raise ValueError("not a webp")


def mono_width(text: str, size: float) -> float:
    return len(text) * size * MONO_ADVANCE
