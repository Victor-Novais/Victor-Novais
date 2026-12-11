"""Terminal card ("neofetch" style) with live GitHub numbers.

    GH_TOKEN=... python3 scripts/terminal_card.py          # real data
    python3 scripts/terminal_card.py --mock                 # offline preview

Writes generated/terminal-{light,dark}[-en].svg. Stdlib only, so the
GitHub Action needs no install step. If the API fails, nothing is written
and the previous SVGs stay in place.
"""
from __future__ import annotations

import base64
import datetime as dt
import json
import os
import pathlib
import sys
import urllib.request
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
from common import MONO, N_GO, N_PIXELS, PIXEL_CSS, THEMES  # noqa: E402

LOGIN = os.environ.get("GH_LOGIN", "Victor-Novais")
FONT = ROOT / "assets" / "fonts" / "jetbrains-mono-subset.woff2"
OUT = ROOT / "generated"
API = "https://api.github.com/graphql"

FS = 17            # font size
CW = FS * 0.6      # mono char width
LH = 29            # line height
COL = 64           # chars per full row
HALF = 31          # chars per half row

PROFILE = {
    "pt": {
        "rows": [
            ("OS", "Fedora Linux"),
            ("Local", "Salvador, BA, Brasil"),
            ("Formação", "Engenharia de Software · UCSal"),
            ("Curso", "Desenvolvimento Full Stack · Cubos Academy"),
            ("Linguagens", "Java, TypeScript, JavaScript, C#"),
            ("Front-end", "React, Next.js, Angular, Tailwind"),
            ("Back-end", "Spring Boot, NestJS, Node.js, .NET"),
            ("Dados", "PostgreSQL, MongoDB, Redis, Prisma"),
            ("Práticas", "Clean Architecture, DDD, testes, Docker"),
            ("Aprendendo", ".NET e Angular"),
        ],
        "uptime": "No GitHub há",
        "gh": "GitHub",
        "contact": "Contato",
        "repos": "Repos", "stars": "Estrelas", "commits": "Commits", "followers": "Seguidores",
        "lines": "Linhas de código",
        "github": "GitHub", "mail": "E-mail", "linkedin": "LinkedIn",
        "updated": "atualizado em",
        "units": ("ano", "anos", "mês", "meses", "dia", "dias"),
        "date": "%d/%m/%Y",
    },
    "en": {
        "rows": [
            ("OS", "Fedora Linux"),
            ("Location", "Salvador, Brazil"),
            ("Education", "Software Engineering · UCSal"),
            ("Bootcamp", "Full Stack Development · Cubos Academy"),
            ("Languages", "Java, TypeScript, JavaScript, C#"),
            ("Front end", "React, Next.js, Angular, Tailwind"),
            ("Back end", "Spring Boot, NestJS, Node.js, .NET"),
            ("Data", "PostgreSQL, MongoDB, Redis, Prisma"),
            ("Practices", "Clean Architecture, DDD, testing, Docker"),
            ("Learning", ".NET and Angular"),
        ],
        "uptime": "On GitHub for",
        "gh": "GitHub",
        "contact": "Contact",
        "repos": "Repos", "stars": "Stars", "commits": "Commits", "followers": "Followers",
        "lines": "Lines of code",
        "github": "GitHub", "mail": "Email", "linkedin": "LinkedIn",
        "updated": "updated on",
        "units": ("year", "years", "month", "months", "day", "days"),
        "date": "%Y-%m-%d",
    },
}


# --------------------------------------------------------------------------- data
def gql(token: str, query: str, variables: dict) -> dict:
    req = urllib.request.Request(
        API, data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "terminal-card"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


def fetch(token: str) -> dict:
    user = gql(token, """
      query($login:String!){ user(login:$login){
        id createdAt followers{totalCount}
        contributionsCollection{ contributionYears }
        repositories(ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false, first:100){
          totalCount nodes{ name stargazerCount defaultBranchRef{ name } } } } }""",
               {"login": LOGIN})["user"]

    commits = 0
    for year in user["contributionsCollection"]["contributionYears"]:
        c = gql(token, """
          query($login:String!,$from:DateTime!,$to:DateTime!){ user(login:$login){
            contributionsCollection(from:$from,to:$to){
              totalCommitContributions restrictedContributionsCount } } }""",
                {"login": LOGIN, "from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"})
        cc = c["user"]["contributionsCollection"]
        commits += cc["totalCommitContributions"] + cc["restrictedContributionsCount"]

    add = dele = 0
    for repo in user["repositories"]["nodes"]:
        if not repo["defaultBranchRef"]:
            continue
        cursor = None
        while True:
            d = gql(token, """
              query($owner:String!,$name:String!,$id:ID!,$after:String){
                repository(owner:$owner,name:$name){ defaultBranchRef{ target{ ... on Commit{
                  history(first:100, after:$after, author:{id:$id}){
                    pageInfo{ hasNextPage endCursor } nodes{ additions deletions } } } } } } }""",
                    {"owner": LOGIN, "name": repo["name"], "id": user["id"], "after": cursor})
            hist = d["repository"]["defaultBranchRef"]["target"]["history"]
            for n in hist["nodes"]:
                add += n["additions"]
                dele += n["deletions"]
            if not hist["pageInfo"]["hasNextPage"]:
                break
            cursor = hist["pageInfo"]["endCursor"]

    return {
        "created": user["createdAt"][:10],
        "followers": user["followers"]["totalCount"],
        "repos": user["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in user["repositories"]["nodes"]),
        "commits": commits,
        "add": add,
        "del": dele,
    }


MOCK = {"created": "2023-01-13", "followers": 37, "repos": 38, "stars": 1,
        "commits": 1287, "add": 412_930, "del": 118_204}


# --------------------------------------------------------------------------- render
def num(n: int, lang: str) -> str:
    s = f"{n:,}"
    return s.replace(",", ".") if lang == "pt" else s


def since(created: str, today: dt.date, lang: str) -> str:
    y1, m1, d1 = map(int, created.split("-"))
    years = today.year - y1
    months = today.month - m1
    days = today.day - d1
    if days < 0:
        months -= 1
        prev = (today.replace(day=1) - dt.timedelta(days=1))
        days += prev.day
    if months < 0:
        years -= 1
        months += 12
    u = PROFILE[lang]["units"]
    pick = lambda n, a, b: f"{n} {a if n == 1 else b}"  # noqa: E731
    return f"{pick(years, u[0], u[1])}, {pick(months, u[2], u[3])}, {pick(days, u[4], u[5])}"


def kv(key: str, val: str, width: int) -> list[tuple[str, str]]:
    dots = max(2, width - len(key) - len(val) - 2)
    return [("key", key), ("dots", " " + "." * dots + " "), ("val", val)]


def render(theme: str, lang: str, data: dict, today: dt.date) -> str:
    t, p = THEMES[theme], PROFILE[lang]
    font = base64.b64encode(FONT.read_bytes()).decode()

    # Each line is a list of segments; a segment is (class, text) or ("gap", n_chars).
    lines: list[list] = [
        [("go", "victor"), ("val", "@"), ("go", "novais")],
        [("rule", "─" * COL)],
    ]
    for k, v in p["rows"]:
        lines.append(kv(k, v, COL))
    lines.append(kv(p["uptime"], since(data["created"], today, lang), COL))
    lines.append([])
    lines.append([("head", f"─ {p['gh']} "), ("rule", "─" * (COL - len(p["gh"]) - 3))])
    lines.append(kv(p["repos"], num(data["repos"], lang), HALF) + [("gap", COL - 2 * HALF)]
                 + kv(p["stars"], num(data["stars"], lang), HALF))
    lines.append(kv(p["commits"], num(data["commits"], lang), HALF) + [("gap", COL - 2 * HALF)]
                 + kv(p["followers"], num(data["followers"], lang), HALF))
    lines.append(loc_line(p["lines"], data, lang))
    lines.append([])
    lines.append([("head", f"─ {p['contact']} "), ("rule", "─" * (COL - len(p["contact"]) - 3))])
    lines.append(kv(p["github"], "github.com/Victor-Novais", COL))
    lines.append(kv(p["mail"], "dev.victornovais@gmail.com", COL))
    lines.append(kv(p["linkedin"], "in/victor-novais-", COL))

    X0, Y0 = 360, 112
    W = int(X0 + COL * CW + 56)
    H = Y0 + len(lines) * LH + 74

    colors = {"go": t["go_text"], "key": t["go_text"], "dots": t["line"], "val": t["ink"],
              "rule": t["line"], "head": t["faint"], "add": t["go_text"], "del": t["faint"]}

    text = []
    for i, segs in enumerate(lines):
        if not segs:
            continue
        y = Y0 + i * LH
        spans = []
        for cls, s in segs:
            if cls == "gap":
                spans.append(" " * s)
            else:
                w = ' font-weight="700"' if cls in ("go",) else ""
                spans.append(f'<tspan fill="{colors[cls]}"{w}>{escape(s)}</tspan>')
        text.append(f'<text class="line" x="{X0}" y="{y}" xml:space="preserve" '
                    f'style="animation-delay:{0.3 + i * 0.045:.3f}s">{"".join(spans)}</text>')

    # Pixel N on the left, like the logo in neofetch
    step = 46
    nx, ny = 64, Y0 + 10
    pix = []
    for i, (c, r) in enumerate(N_PIXELS):
        pix.append(f'<rect class="px" x="{nx + c * step}" y="{ny + r * step}" width="{step * .9:.1f}" '
                   f'height="{step * .9:.1f}" rx="{step * .11:.1f}" fill="{t["ink"]}" '
                   f'style="animation-delay:{.15 + i * .06:.2f}s"/>')
    c, r = N_GO
    pix.append(f'<rect class="px go" x="{nx + c * step}" y="{ny + r * step}" width="{step * .9:.1f}" '
               f'height="{step * .9:.1f}" rx="{step * .11:.1f}" fill="{t["go"]}" '
               f'style="animation-delay:1s,1.8s"/>')
    # palette strip under the N (neofetch color blocks)
    sw = [t["ink"], t["muted"], t["faint"], t["line"], t["go_text"], t["go"]]
    for i, col in enumerate(sw):
        pix.append(f'<rect x="{nx + i * 39}" y="{ny + 5 * step + 24}" width="33" height="18" rx="3" fill="{col}"/>')

    stamp = f'{p["updated"]} {today.strftime(p["date"])}'
    prompt_y = H - 34
    chrome = (
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="2"/>'
        f'<path d="M1 21a20 20 0 0 1 20-20h{W - 42}a20 20 0 0 1 20 20v31H1z" fill="{t["surface"]}"/>'
        f'<rect x="1" y="52" width="{W - 2}" height="1.5" fill="{t["line"]}"/>'
        f'<circle cx="32" cy="27" r="7" fill="{t["line"]}"/><circle cx="56" cy="27" r="7" fill="{t["line"]}"/>'
        f'<circle cx="80" cy="27" r="7" fill="{t["go"]}"/>'
        f'<text x="{W / 2}" y="32" text-anchor="middle" font-size="15" fill="{t["faint"]}">victor@novais: ~</text>'
        f'<text x="64" y="{prompt_y}" font-size="{FS}" xml:space="preserve">'
        f'<tspan fill="{t["go_text"]}" font-weight="700">victor@novais</tspan>'
        f'<tspan fill="{t["faint"]}">:~$ </tspan><tspan class="cur" fill="{t["go"]}">█</tspan></text>'
        f'<text x="{W - 32}" y="{prompt_y}" text-anchor="end" font-size="14" fill="{t["faint"]}">{escape(stamp)}</text>'
    )
    css = (f"@font-face{{font-family:'JetBrains Mono';font-weight:400 700;"
           f"src:url(data:font/woff2;base64,{font}) format('woff2');}}"
           f"text{{font-family:{MONO};font-size:{FS}px}}"
           ".cur{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}" + PIXEL_CSS)
    title = "Victor Novais: " + ", ".join(v for _, v in p["rows"])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title><style>{css}</style>'
            f'{chrome}{"".join(pix)}{"".join(text)}</svg>\n')


def loc_line(key: str, data: dict, lang: str) -> list[tuple[str, str]]:
    a, d = "+" + num(data["add"], lang), "-" + num(data["del"], lang)
    dots = max(2, COL - len(key) - len(a) - len(d) - 5)
    return [("key", key), ("dots", " " + "." * dots + " "), ("add", a), ("dots", " / "), ("del", d)]


def main() -> int:
    mock = "--mock" in sys.argv
    if mock:
        data = MOCK
    else:
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            print("GH_TOKEN is not set (use --mock for an offline preview)", file=sys.stderr)
            return 1
        try:
            data = fetch(token)
        except Exception as e:  # keep the previous SVGs on any API failure
            print(f"GitHub API failed, keeping previous card: {e}", file=sys.stderr)
            return 1
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).date()
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        for lang in PROFILE:
            sfx = "" if lang == "pt" else "-en"
            path = OUT / f"terminal-{theme}{sfx}.svg"
            path.write_text(render(theme, lang, data, today), encoding="utf-8")
            print(f"wrote {path.relative_to(ROOT)}")
    print(json.dumps(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
