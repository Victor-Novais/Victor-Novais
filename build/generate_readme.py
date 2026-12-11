"""Generate README.md (PT-BR) and README.en.md.

    python3 build/generate_readme.py

"""
from __future__ import annotations

import re

from common import ROOT
from generate_assets import LINKS

RAW = "https://raw.githubusercontent.com/Victor-Novais/Victor-Novais/main"
GH = "https://github.com/Victor-Novais"
LINK_URLS = {
    "github": GH,
    "linkedin": "https://www.linkedin.com/in/victor-novais-/",
    "email": "mailto:dev.victornovais@gmail.com",
}
STACK = [  # (label pt, label en, skillicons ids, alt, extra libs)
    ("Linguagens", "Languages", "java,ts,js,cs,html,css",
     "Java, TypeScript, JavaScript, C#, HTML, CSS", ""),
    ("Back-end", "Back end", "spring,nodejs,nestjs,express,dotnet",
     "Spring Boot, Node.js, NestJS, Express, .NET",
     "Spring Security · Spring Data JPA · Lombok · JWT · Passport · BullMQ · OpenAPI"),
    ("Front-end", "Front end", "react,nextjs,angular,vite,tailwind,materialui",
     "React, Next.js, Angular, Vite, Tailwind CSS, Material UI",
     "shadcn/ui · Radix UI · TanStack Query · React Hook Form · Zod · Framer Motion · Angular Material"),
    ("Dados", "Data", "postgres,mongodb,redis,prisma,hibernate,supabase",
     "PostgreSQL, MongoDB, Redis, Prisma, Hibernate, Supabase",
     "Flyway · Knex · Mongoose"),
    ("Testes", "Testing", "jest,vitest",
     "Jest, Vitest", "JUnit 5 · Testcontainers · Playwright · Testing Library · Supertest"),
    ("DevOps & ferramentas", "DevOps & tools", "docker,git,github,githubactions,maven,vscode,figma,vercel,electron",
     "Docker, Git, GitHub, GitHub Actions, Maven, VS Code, Figma, Vercel, Electron", ""),
    ("Sistemas", "Systems", "linux,windows,apple", "Linux, Windows, macOS", ""),
]

T = {
    "pt": dict(
        file="README.md", sfx="",
        lang='<b>PT-BR</b> · <a href="./README.en.md">English</a>',
        hdr_alt="Victor Novais, desenvolvedor full stack em Salvador",
        h_about="Sobre mim",
        about="""Sou desenvolvedor full stack em Salvador, BA. Gosto de construir software de ponta a ponta: APIs em **NestJS**, **Java** e **C#/.NET**, e interfaces em **React** e **Angular** com **TypeScript**.

Me importo com arquitetura (Clean Architecture, DDD), código testado e uma boa experiência tanto para quem usa quanto para quem mantém. Minha base vem da Engenharia de Software na UCSal e da formação Full Stack da Cubos Academy.""",
        term_alt="Card estilo terminal com sistema, formação, stack, práticas e números do GitHub, atualizado todo dia",
        h_stack="Stack",
        h_contrib="Contribuições", h_ach="Conquistas",
        ach_alt="Conquistas no GitHub calculadas pelo metrics, com nível de cada uma",
        iso_alt="Calendário isométrico de contribuições do último ano, com streak atual, melhor streak e média por dia",
        foot_alt="Obrigado pela visita. Aberto a conversas sobre código, open source e novas oportunidades.",
        top="↑ voltar ao topo", repos="Repositórios",
    ),
    "en": dict(
        file="README.en.md", sfx="-en",
        lang='<a href="./README.md">PT-BR</a> · <b>English</b>',
        hdr_alt="Victor Novais, full stack developer in Salvador, Brazil",
        h_about="About me",
        about="""I'm a full stack developer from Salvador, Brazil. I like building software end to end: APIs with **NestJS**, **Java** and **C#/.NET**, and interfaces with **React** and **Angular** in **TypeScript**.

I care about architecture (Clean Architecture, DDD), tested code and a good experience both for users and for whoever maintains it. My background is Software Engineering at UCSal and the Full Stack program at Cubos Academy.""",
        term_alt="Terminal-style card with OS, education, stack, practices and GitHub numbers, updated daily",
        h_stack="Stack",
        h_contrib="Contributions", h_ach="Achievements",
        ach_alt="GitHub achievements computed by metrics, with the rank of each one",
        iso_alt="Isometric contribution calendar for the last year, with current streak, best streak and daily average",
        foot_alt="Thanks for stopping by. Open to conversations about code, open source and new opportunities.",
        top="↑ back to top", repos="Repositories",
    ),
}

def pic(path: str, alt: str, width: str | None = None, height: int | None = None) -> str:
    attrs = (f' width="{width}"' if width else "") + (f' height="{height}"' if height else "")
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{RAW}/{path.format(t="dark")}">'
            f'<img alt="{alt}" src="{RAW}/{path.format(t="light")}"{attrs}></picture>')


def skills(ids: str, alt: str) -> str:
    # Commas must be encoded: inside srcset a bare comma separates image candidates.
    u = f"https://skillicons.dev/icons?i={ids.replace(',', '%2C')}&perline=13&theme={{t}}"
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{u.format(t="dark")}">'
            f'<img alt="{alt}" src="{u.format(t="light")}"></picture>')


def build(lang: str) -> str:
    c = T[lang]
    s = c["sfx"]
    links = "\n  ".join(f'<a href="{LINK_URLS[i]}">{pic("assets/link-" + i + "-{t}.svg", label, height=34)}</a>'
                        for i, label in LINKS)
    ids = ",".join(g[2] for g in STACK)
    alt = ", ".join(g[3] for g in STACK)
    stack = f'<p align="center">\n  {skills(ids, alt)}\n</p>'


    return f"""<div align="right"><sub>{c['lang']}</sub></div>

<a href="{GH}">{pic("assets/header-{t}" + s + ".svg", c['hdr_alt'], width="100%")}</a>

<p align="center">
  {links}
</p>

### {c['h_about']}

{c['about']}

<p align="center">
  {pic("generated/terminal-{t}" + s + ".svg", c['term_alt'], width="100%")}
</p>

### {c['h_stack']}

{stack}

### {c['h_contrib']}

<p align="center">
  {pic("generated/isocalendar-{t}.svg", c['iso_alt'], width="100%")}
</p>

### {c['h_ach']}

<p align="center">
  {pic("generated/achievements-{t}.svg", c['ach_alt'], width="100%")}
</p>

<br>

<a href="{GH}">{pic("assets/footer-{t}" + s + ".svg", c['foot_alt'], width="100%")}</a>

<p align="center">
  {links}
</p>
<p align="center"><sub><a href="#">{c['top']}</a> · <a href="{GH}?tab=repositories">{c['repos']}</a></sub></p>
"""


def main() -> None:
    for lang, c in T.items():
        (ROOT / c["file"]).write_text(build(lang), encoding="utf-8")
        print(f"wrote {c['file']}")


if __name__ == "__main__":
    main()
