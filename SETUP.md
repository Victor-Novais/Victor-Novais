# Como publicar este perfil

1. Crie (ou use) o repositório público **Victor-Novais/Victor-Novais** e envie esta pasta para a branch `main`.
2. Crie um token clássico em GitHub → Settings → Developer settings → Personal access tokens **só com escopos de leitura: `read:user`, `read:org`, `read:packages`, `read:project` e `gist`** (ele é lido por código de terceiros, o metrics; os commits usam o token padrão do Actions).
   Salve como o secret **`METRICS_TOKEN`** em Settings → Secrets and variables → Actions do repositório.
3. Em Actions, rode à mão (**Run workflow**): **Terminal card** e **Metrics**.
   Até isso acontecer, o calendário isométrico aparece quebrado e o card terminal mostra números de exemplo.
4. Abra o perfil nos temas claro e escuro e no app do celular.

## Workflows
| Workflow | Quando roda | Gera |
|---|---|---|
| `terminal-card.yml` | todo dia 03:30 e quando `scripts/` muda | `generated/terminal-*.svg` |
| `metrics.yml` | todo dia 03:15 e quando ele ou `scripts/theme_metrics.py` mudam | `generated/raw/*.svg` (metrics) → `generated/{isocalendar,achievements}-{light,dark}.svg` (identidade do site) |

## Editar
- Header, botões e cards de projeto: `build/generate_assets.py` → `python3 build/generate_assets.py`
- Texto do README: `build/generate_readme.py` → `python3 build/generate_readme.py` 
- Cores e o "N" de pixels: `build/common.py`
- Linhas do card terminal (OS, formação, "Aprendendo"…): `PROFILE` em `scripts/terminal_card.py`; `--mock` gera prévia sem token
- Prévia local: `python3 build/readme_preview.py` e abra `build/readme.html` num servidor local
- Depois de mudar um SVG, o GitHub pode mostrar a versão antiga por algumas horas (cache do camo)
