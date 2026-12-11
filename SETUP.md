# Como publicar este perfil

1. Crie (ou use) o repositório público **Victor-Novais/Victor-Novais** e envie esta pasta para a branch `main`.
2. Crie um token clássico em GitHub → Settings → Developer settings → Personal access tokens, com os escopos `read:user` e `repo`.
   Salve como o secret **`METRICS_TOKEN`** em Settings → Secrets and variables → Actions do repositório.
3. Em Actions, rode à mão (**Run workflow**): **Terminal card**, **Metrics** e **Recent activity**.
   Até isso acontecer, o calendário isométrico, as linguagens, os hábitos e as conquistas aparecem quebrados,
   e o card terminal mostra números de exemplo.
4. Abra o perfil nos temas claro e escuro e no app do celular.

## Workflows
| Workflow | Quando roda | Gera |
|---|---|---|
| `terminal-card.yml` | todo dia 03:30 e quando `scripts/` muda | `generated/terminal-*.svg` |
| `metrics.yml` | todo dia 03:15 | `generated/{isocalendar,languages,habits,achievements}-{light,dark}.svg` |
| `activity.yml` | a cada 6 h | bloco entre `<!--START_SECTION:activity-->` e `<!--END_SECTION:activity-->` |

## Editar
- Header, botões e cards de projeto: `build/generate_assets.py` → `python3 build/generate_assets.py`
- Texto do README: `build/generate_readme.py` → `python3 build/generate_readme.py` (mantém o bloco de atividade)
- Cores e o "N" de pixels: `build/common.py`
- Linhas do card terminal (OS, formação, "Aprendendo"…): `PROFILE` em `scripts/terminal_card.py`; `--mock` gera prévia sem token
- Prévia local: `python3 build/readme_preview.py` e abra `build/readme.html` num servidor local
- Depois de mudar um SVG, o GitHub pode mostrar a versão antiga por algumas horas (cache do camo)
