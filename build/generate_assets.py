"""Generate the static SVGs of the profile README.

    python3 build/generate_assets.py

Writes assets/*.svg in light and dark, in PT and EN where there is text.
Stdlib only. Fonts are subset through Google Fonts (`text=`) and embedded,
because an SVG inside <img> cannot load external fonts.
"""
from __future__ import annotations

import random
import re
import textwrap

from common import (CYCLE, MONO, PIXEL_CSS, ROOT, SANS, THEMES, esc, fonts_css, mono_width,
                    pixel_n, svg_doc)

OUT = ROOT / "assets"
LANGS = ("pt", "en")

COPY = {
    "pt": {
        "prompt": "victor@novais:~$ whoami",
        "role": "Desenvolvedor Full Stack",
        "tagline": "do banco de dados à ",
        "tagline_go": "interface",
        "meta": "Salvador, BA  ·  TypeScript · React · Angular · NestJS · Java · C#",
    },
    "en": {
        "prompt": "victor@novais:~$ whoami",
        "role": "Full Stack Developer",
        "tagline": "from database to ",
        "tagline_go": "interface",
        "meta": "Salvador, Brazil  ·  TypeScript · React · Angular · NestJS · Java · C#",
    },
}


LINKS = [  # (file id, label)
    ("github", "GitHub"),
    ("linkedin", "LinkedIn"),
    ("email", "E-mail"),
]
# Brand logos from simple-icons (CC0), kept in build/icons. None = use the theme ink.
LINK_ICONS = {"github": ("github", None), "linkedin": ("linkedin", "#0A66C2"), "email": ("gmail", "#EA4335")}


def icon_path(name: str) -> str:
    svg = (ROOT / "build" / "icons" / f"{name}.svg").read_text()
    return re.search(r' d="([^"]+)"', svg).group(1)

FADE_CSS = (f".up{{animation:up {CYCLE}s cubic-bezier(.23,1,.32,1) infinite both}}"
            "@keyframes up{0%{opacity:0;transform:translateY(8px)}6%,84%{opacity:1;transform:translateY(0)}"
            "92%,100%{opacity:0;transform:translateY(-4px)}}"
            ".cur{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}")


def write(name: str, svg: str) -> None:
    (OUT / name).write_text(svg, encoding="utf-8")
    print(f"  {name:38s} {len(svg) / 1024:6.1f} KB")


# --------------------------------------------------------------------------- header
def header(theme: str, lang: str) -> str:
    t, c = THEMES[theme], COPY[lang]
    W, H = 1200, 340
    sans_text = "Victor Novais" + c["role"] + c["tagline"] + c["tagline_go"] + " ·"
    mono_text = c["prompt"] + c["meta"] + "█"
    css = fonts_css(sans_text, mono_text) + PIXEL_CSS + FADE_CSS + (
        f".sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}")

    body = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="24" fill="{t["bg"]}" '
            f'stroke="{t["line"]}" stroke-width="2"/>']
    # Pixel N
    body.append(pixel_n(72, 64, 40, ink=t["ink"], go=t["go"]))
    x = 330
    body.append(f'<text class="mono up" x="{x}" y="92" font-size="18" fill="{t["faint"]}" '
                f'style="animation-delay:.25s">{esc(c["prompt"])}'
                f'<tspan class="cur" fill="{t["go"]}"> █</tspan></text>')
    body.append(f'<text class="sans up" x="{x - 4}" y="170" font-size="78" font-weight="700" '
                f'letter-spacing="-2.5" fill="{t["ink"]}" style="animation-delay:.4s">Victor Novais</text>')
    body.append(f'<text class="sans up" x="{x}" y="218" font-size="27" font-weight="500" '
                f'fill="{t["muted"]}" style="animation-delay:.55s">{esc(c["role"])} · {esc(c["tagline"])}'
                f'<tspan fill="{t["go_text"]}" font-weight="700">{esc(c["tagline_go"])}</tspan></text>')
    body.append(f'<text class="mono up" x="{x}" y="262" font-size="17" fill="{t["faint"]}" '
                f'style="animation-delay:.7s">{esc(c["meta"])}</text>')
    # "Terra lavrada": two furrows of pixels; green sprouts get denser to the right.
    rnd = random.Random(7)
    step, size = 14, 9
    for row, y in enumerate((292, 308)):
        n = (W - 2 * 72) // step + 1
        for i in range(n):
            px = 72 + i * step
            p = (i / n) ** 2.2 * 0.85
            green = rnd.random() < p
            fill = t["go"] if green else t["line"]
            op = 1 if green else (0.55 + 0.45 * rnd.random())
            delay = 0.8 + i * 0.012 + row * 0.08
            body.append(f'<rect class="px" x="{px}" y="{y}" width="{size}" height="{size}" rx="1.6" '
                        f'fill="{fill}" opacity="{op:.2f}" style="animation-delay:{delay:.2f}s"/>')
    title = f"Victor Novais: {c['role']}. {c['tagline']}{c['tagline_go']}."
    return svg_doc(W, H, title, css, "".join(body))


# --------------------------------------------------------------------------- divider
def divider(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 24
    rnd = random.Random(3)
    step, size = 16, 10
    body = []
    n = W // step
    for i in range(n):
        green = rnd.random() < 0.06
        body.append(f'<rect class="px" x="{i * step + 3}" y="7" width="{size}" height="{size}" rx="1.8" '
                    f'fill="{t["go"] if green else t["line"]}" '
                    f'style="animation-delay:{i * 0.01:.2f}s"/>')
    return svg_doc(W, H, "", PIXEL_CSS, "".join(body))


# --------------------------------------------------------------------------- pills
def pill(theme: str, label: str, *, icon: str | None = None, icon_color: str | None = None,
         filled: bool = False) -> str:
    t = THEMES[theme]
    fs, padx, H = 15, 18, 40
    ic = 20 if icon else 9
    text_w = mono_width(label, fs)
    W = round(padx + ic + 10 + text_w + padx)
    css = fonts_css(mono_text=label) + f".mono{{font-family:{MONO}}}"
    bg = t["go"] if filled else t["bg"]
    stroke = t["go"] if filled else t["line"]
    fg = t["on_go"] if filled else t["ink"]
    if icon:
        # LinkedIn blue is too dark on night; lighten it there.
        color = icon_color or t["ink"]
        if theme == "dark" and color == "#0A66C2":
            color = "#4D9DE0"
        mark = (f'<path transform="translate({padx} {(H - ic) / 2}) scale({ic / 24})" '
                f'fill="{color}" d="{icon_path(icon)}"/>')
    else:
        mark = (f'<rect x="{padx}" y="{(H - ic) / 2}" width="{ic}" height="{ic}" rx="1.6" '
                f'fill="{t["on_go"] if filled else t["go"]}"/>')
    body = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{(H - 2) / 2}" fill="{bg}" '
            f'stroke="{stroke}" stroke-width="1.5"/>{mark}'
            f'<text class="mono" x="{padx + ic + 10}" y="{H / 2 + fs * 0.36:.1f}" font-size="{fs}" '
            f'font-weight="{600 if filled else 500}" fill="{fg}">{esc(label)}</text>')
    return svg_doc(W, H, label, css, body)


# --------------------------------------------------------------------------- chips
def chips_svg(t: dict, chips: list[str], x: float, y: float, fs: float = 14) -> str:
    out, cx = [], x
    for ch in chips:
        w = mono_width(ch, fs) + 24
        out.append(f'<rect x="{cx}" y="{y}" width="{w:.1f}" height="30" rx="15" fill="none" '
                   f'stroke="{t["line"]}" stroke-width="1.5"/>'
                   f'<text class="mono" x="{cx + 12}" y="{y + 20}" font-size="{fs}" fill="{t["muted"]}">'
                   f'{esc(ch)}</text>')
        cx += w + 8
    return "".join(out)


# --------------------------------------------------------------------------- footer
FOOTER = {
    "pt": {"cmd": "victor@novais:~$ exit", "title": "Obrigado pela visita.",
           "line": "Aberto a conversas sobre código, open source e novas oportunidades.",
           "meta": "Salvador, BA  ·  github.com/Victor-Novais"},
    "en": {"cmd": "victor@novais:~$ exit", "title": "Thanks for stopping by.",
           "line": "Open to conversations about code, open source and new opportunities.",
           "meta": "Salvador, Brazil  ·  github.com/Victor-Novais"},
}


def footer(theme: str, lang: str) -> str:
    """Closing card that mirrors the header. Its sequence loops, so it plays whenever
    someone scrolls down to it."""
    t, c = THEMES[theme], FOOTER[lang]
    W, H = 1200, 250
    css = fonts_css(c["title"] + c["line"], c["cmd"] + c["meta"] + "█") + PIXEL_CSS + FADE_CSS + (
        f".sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}")
    body = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="24" fill="{t["bg"]}" '
            f'stroke="{t["line"]}" stroke-width="2"/>']
    # Furrows mirrored from the header: green is dense on the left and fades out.
    rnd = random.Random(11)
    step, size = 14, 9
    n = (W - 2 * 72) // step + 1
    for row, y in enumerate((34, 50)):
        for i in range(n):
            p = (1 - i / n) ** 2.2 * 0.85
            green = rnd.random() < p
            fill = t["go"] if green else t["line"]
            op = 1 if green else (0.55 + 0.45 * rnd.random())
            body.append(f'<rect class="px" x="{72 + i * step}" y="{y}" width="{size}" height="{size}" rx="1.6" '
                        f'fill="{fill}" opacity="{op:.2f}" style="animation-delay:{(n - i) * 0.012 + row * 0.08:.2f}s"/>')
    body.append(pixel_n(72, 98, 24, ink=t["ink"], go=t["go"], delay0=0.3, stagger=0.05))
    x = 228
    body.append(f'<text class="mono up" style="animation-delay:.2s" x="{x}" y="114" font-size="17" fill="{t["faint"]}" '
                f'>{esc(c["cmd"])}<tspan class="cur" fill="{t["go"]}"> █</tspan></text>')
    body.append(f'<text class="sans up" style="animation-delay:.35s" x="{x - 2}" y="164" font-size="46" font-weight="700" letter-spacing="-1.2" '
                f'fill="{t["ink"]}">{esc(c["title"])}</text>')
    body.append(f'<text class="sans up" style="animation-delay:.5s" x="{x}" y="200" font-size="21" fill="{t["muted"]}" '
                f'>{esc(c["line"])}</text>')
    body.append(f'<text class="mono up" style="animation-delay:.2s" x="{W - 72}" y="114" text-anchor="end" font-size="15" fill="{t["faint"]}" '
                f'>{esc(c["meta"])}</text>')
    return svg_doc(W, H, f'{c["title"]} {c["line"]}', css, "".join(body))


def main() -> None:
    OUT.mkdir(exist_ok=True)
    print("assets/")
    for theme in THEMES:
        write(f"divider-{theme}.svg", divider(theme))
        for _id, label in LINKS:
            name, color = LINK_ICONS[_id]
            write(f"link-{_id}-{theme}.svg", pill(theme, label, icon=name, icon_color=color))
        for lang in LANGS:
            sfx = "" if lang == "pt" else "-en"
            write(f"header-{theme}{sfx}.svg", header(theme, lang))
            write(f"footer-{theme}{sfx}.svg", footer(theme, lang))


if __name__ == "__main__":
    main()
