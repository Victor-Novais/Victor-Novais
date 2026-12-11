"""Apply the novais.dev.br identity to the SVGs rendered by lowlighter/metrics.

    python3 scripts/theme_metrics.py

Reads generated/raw/{isocalendar,achievements}.svg (the plugin output, untouched)
and writes generated/{name}-{light,dark}.svg. Only colors and fonts change: the
layout and height computed by metrics stay as they are. Stdlib only.

Why post-process instead of metrics' `extras_css`: metrics measures the page to
size the SVG, so CSS that touches layout there can break the height. Here we only
recolor, and we can embed the site font (an SVG inside <img> can't load fonts).
"""
from __future__ import annotations

import base64
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
from common import THEMES  # noqa: E402

RAW = ROOT / "generated" / "raw"
OUT = ROOT / "generated"
FONT = ROOT / "assets" / "fonts" / "bricolage-subset.woff2"

# GitHub's contribution levels (as metrics renders them) -> the site's greens.
LEVELS = ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"]
GREENS = {
    "light": ["#E5E3DE", "#B9EBD0", "#6FD9A3", "#16C071", "#02743E"],
    "dark": ["#262626", "#0E3B25", "#02743E", "#16C071", "#3EE08F"],
}


def css(theme: str) -> str:
    t = THEMES[theme]
    font = base64.b64encode(FONT.read_bytes()).decode()
    tiles = "".join(f'path[fill="{a}"]{{fill:{b}!important}}' for a, b in zip(LEVELS, GREENS[theme]))
    # Achievement ranks on a single green scale instead of rainbow colors.
    rank = {"s": t["go"], "a": t["go_text"], "b": t["muted"], "c": t["faint"], "x": t["line"],
            "secret": t["go"]}
    ranks = "".join(
        f".achievement.{r} .gauge.info{{color:{c}!important}}"
        f".achievement.{r} .value{{background-color:transparent!important;color:{c}!important}}"
        for r, c in rank.items())
    return (
        f"@font-face{{font-family:'Bricolage Grotesque';font-weight:400 800;"
        f"src:url(data:font/woff2;base64,{font}) format('woff2');}}"
        f"svg,div,span,section{{font-family:'Bricolage Grotesque',-apple-system,'Segoe UI',sans-serif!important}}"
        f"svg{{color:{t['muted']}!important}}"
        f"h2,h2.field{{color:{t['go_text']}!important;font-weight:600!important}}"
        f"h3,h3.field{{color:{t['ink']}!important;font-weight:500!important}}"
        f".field{{color:{t['muted']}!important}}"
        f".field svg,h3 svg{{fill:{t['faint']}!important}}h2 svg{{fill:{t['go_text']}!important}}"
        f"{tiles}"
        f".achievement .title{{color:{t['ink']}!important;font-weight:600}}"
        f".achievement .title .prefix{{color:{t['go_text']}!important}}"
        f".achievement .text,.achievement .unlock{{color:{t['muted']}!important}}"
        f".achievement .gh{{color:{t['faint']}!important;border-color:{t['line']}!important}}"
        f"{ranks}"
        "@media (prefers-reduced-motion:reduce){.gauge-arc{animation:none!important}}"
    )


def theme_svg(raw: str, theme: str) -> str:
    # Appended last so it wins over the template's own <style> blocks.
    i = raw.rfind("</svg>")
    return raw[:i] + f"<style>{css(theme)}</style>" + raw[i:]


def main() -> int:
    names = [p.stem for p in sorted(RAW.glob("*.svg"))]
    if not names:
        print("no raw SVGs in generated/raw", file=sys.stderr)
        return 1
    for name in names:
        raw = (RAW / f"{name}.svg").read_text(encoding="utf-8")
        if 'class="field error"' in raw:
            # e.g. a plugin that needs the METRICS_TOKEN secret: keep the last good images
            print(f"::warning::{name}: metrics rendered an error, keeping previous images")
            continue
        for theme in THEMES:
            out = OUT / f"{name}-{theme}.svg"
            out.write_text(theme_svg(raw, theme), encoding="utf-8")
            print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
