"""Generate the static SVGs of the profile README.

    python3 build/generate_assets.py

Writes assets/*.svg in light and dark, in PT and EN where there is text.
Stdlib only. Fonts are subset through Google Fonts (`text=`) and embedded,
because an SVG inside <img> cannot load external fonts.
"""
from __future__ import annotations

import random
import textwrap

from common import (MONO, PIXEL_CSS, ROOT, SANS, THEMES, esc, fonts_css, mono_width,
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

REPOS = [
    {
        "name": "novais-boost",
        "desc": {"pt": "Otimizador de Windows 11 com CLI e GUI. Cada ajuste é simulado antes, tem backup e pode ser revertido.",
                 "en": "Windows 11 optimizer with CLI and GUI. Every tweak is simulated first, backed up and reversible."},
        "chips": ["C#", ".NET", "CLI + GUI", "Testes"],
    },
    {
        "name": "promo-api",
        "desc": {"pt": "API com Clean Architecture e bounded contexts (Catalog, Copywriting, Distribution), copy por IA e envio idempotente.",
                 "en": "Clean Architecture API with bounded contexts (Catalog, Copywriting, Distribution), AI copy and idempotent delivery."},
        "chips": ["NestJS", "TypeScript", "DDD"],
    },
    {
        "name": "ASCEND-BACK-END",
        "desc": {"pt": "API REST com autenticação JWT e controle de acesso por perfis (Admin, Avaliador, Cliente).",
                 "en": "REST API with JWT auth and role-based access control (Admin, Reviewer, Client)."},
        "chips": ["NestJS", "Prisma", "PostgreSQL"],
    },
    {
        "name": "Portfolio-Victor-Novais",
        "desc": {"pt": "SPA em React com pré-render próprio (SSR para HTML estático), testes E2E e migração de CRA para Vite.",
                 "en": "React SPA with custom pre-rendering (SSR to static HTML), E2E tests and a CRA to Vite migration."},
        "chips": ["React", "Vite", "TypeScript", "Playwright"],
    },
    {
        "name": "gestao-florestal-api",
        "desc": {"pt": "Sistema de gestão florestal full stack: API em Java e front-end em Angular 21.",
                 "en": "Full stack forest management system: Java API and an Angular 21 front end."},
        "chips": ["Java", "Angular", "TypeScript"],
    },
    {
        "name": "cepro-frontend",
        "desc": {"pt": "Plataforma de vagas de estágio da UCSal, do protótipo no Figma ao front-end em React.",
                 "en": "UCSal's internship platform, from the Figma prototype to a React front end."},
        "chips": ["React", "TypeScript", "Vite", "Figma"],
    },
]

LINKS = [  # (file id, label)
    ("github", "GitHub"),
    ("linkedin", "LinkedIn"),
    ("email", "E-mail"),
]

FADE_CSS = (".up{animation:up .7s cubic-bezier(.22,1,.36,1) both}"
            "@keyframes up{from{opacity:0;transform:translateY(14px)}}"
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
            delay = 1.1 + i * 0.012 + row * 0.08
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
def pill(theme: str, label: str, *, filled: bool = False) -> str:
    t = THEMES[theme]
    fs, padx, H = 15, 20, 40
    dot = 9
    text_w = mono_width(label, fs)
    W = round(padx + dot + 10 + text_w + padx)
    css = fonts_css(mono_text=label) + f".mono{{font-family:{MONO}}}"
    bg = t["go"] if filled else t["bg"]
    stroke = t["go"] if filled else t["line"]
    fg = t["on_go"] if filled else t["ink"]
    dot_fill = t["on_go"] if filled else t["go"]
    body = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{(H - 2) / 2}" fill="{bg}" '
            f'stroke="{stroke}" stroke-width="1.5"/>'
            f'<rect x="{padx}" y="{(H - dot) / 2}" width="{dot}" height="{dot}" rx="1.6" fill="{dot_fill}"/>'
            f'<text class="mono" x="{padx + dot + 10}" y="{H / 2 + fs * 0.36:.1f}" font-size="{fs}" '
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


# --------------------------------------------------------------------------- repo cards
def repo_card(theme: str, lang: str, repo: dict) -> str:
    t = THEMES[theme]
    W, H = 600, 262
    owner = "Victor-Novais /"
    desc_lines = textwrap.wrap(repo["desc"][lang], 54)[:3]
    sans_text = "".join(desc_lines)
    mono_text = owner + repo["name"] + "".join(repo["chips"]) + "↗"
    css = fonts_css(sans_text, mono_text) + f".sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}"
    body = [
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21" fill="{t["surface"]}" '
        f'stroke="{t["line"]}" stroke-width="2"/>',
        f'<rect x="32" y="34" width="12" height="12" rx="2" fill="{t["go"]}"/>',
        f'<text class="mono" x="56" y="45" font-size="15" fill="{t["faint"]}">{esc(owner)}</text>',
        f'<text class="mono" x="32" y="84" font-size="24" font-weight="700" fill="{t["ink"]}">'
        f'{esc(repo["name"])}</text>',
        f'<text class="mono" x="{W - 52}" y="48" font-size="22" fill="{t["faint"]}">↗</text>',
    ]
    y = 122
    for line in desc_lines:
        body.append(f'<text class="sans" x="32" y="{y}" font-size="19" fill="{t["muted"]}">{esc(line)}</text>')
        y += 26
    body.append(chips_svg(t, repo["chips"], 32, H - 52))
    return svg_doc(W, H, f"{repo['name']}: {repo['desc'][lang]}", css, "".join(body))


def main() -> None:
    OUT.mkdir(exist_ok=True)
    print("assets/")
    for theme in THEMES:
        write(f"divider-{theme}.svg", divider(theme))
        for _id, label in LINKS:
            write(f"link-{_id}-{theme}.svg", pill(theme, label))
        for lang in LANGS:
            sfx = "" if lang == "pt" else "-en"
            write(f"header-{theme}{sfx}.svg", header(theme, lang))
            for repo in REPOS:
                write(f"repo-{repo['name'].lower()}-{theme}{sfx}.svg", repo_card(theme, lang, repo))


if __name__ == "__main__":
    main()
