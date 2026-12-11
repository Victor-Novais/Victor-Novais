"""Render README.md roughly like GitHub, for a local look (python3 build/readme_preview.py [en])."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / ("README.en.md" if "en" in sys.argv else "README.md")).read_text()
src = src.replace("https://raw.githubusercontent.com/Victor-Novais/Victor-Novais/main/", "../")
src = src.replace("https://raw.githubusercontent.com/Victor-Novais/Victor-Novais/output/", "../generated/")
html = []
for block in re.split(r"\n\s*\n", src):
    b = block.strip()
    b = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", b)
    b = re.sub(r"(?<![\w*])\*(.+?)\*", r"<i>\1</i>", b)
    if b.startswith("### "): html.append(f"<h3>{b[4:]}</h3>")
    elif b.startswith("> "): html.append(f"<blockquote><p>{b[2:]}</p></blockquote>")
    elif b.startswith("<"): html.append(b)
    else: html.append(f"<p>{b}</p>")
css = """body{margin:0;font:16px/1.5 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#fff;color:#1f2328}
.box{max-width:830px;margin:24px auto;border:1px solid #d0d7de;border-radius:6px;padding:32px}@media(max-width:600px){.box{margin:0;border:0;padding:16px}}
h3{font-size:1.25em;margin:24px 0 16px}a{color:#0969da}img{max-width:100%}
table{border-collapse:collapse;margin:0 auto 16px}td{border:1px solid #d1d9e0;padding:6px 13px}blockquote{margin:0;padding:0 1em;color:#59636e;border-left:.25em solid #d1d9e0}
@media (prefers-color-scheme:dark){body{background:#0d1117;color:#f0f6fc}.box{border-color:#3d444d}a{color:#4493f8}blockquote{color:#9198a1;border-color:#3d444d}td{border-color:#3d444d}}"""
out = ROOT / "build" / ("readme-en.html" if "en" in sys.argv else "readme.html")
out.write_text(f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>README</title><style>{css}</style><div class=box>{''.join(html)}</div>")
print(out)
