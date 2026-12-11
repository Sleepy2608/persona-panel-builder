[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

# persona-panel-builder

`persona-panel-builder` es una Agent Skill (`SKILL.md`) que construye perfiles de encuestados (personas) a partir de conversaciones públicas reales, genera respuestas de encuestas y exporta archivos CSV, JSON, Excel o documentos de perfiles. Cuando se solicita, también puede completar formularios públicos de Google Forms una persona a la vez mediante el navegador.

## Qué hace

- Lee formularios públicos de Google Forms con `parse_google_form.py`, conservando todas las secciones y el entry ID de cada fila en preguntas de cuadrícula (grid), o inspecciona formularios web hacia `survey-schema.json`.
- Recopila reseñas reales, quejas y sentimiento de Reddit, YouTube, noticias, Hacker News y páginas web (`fetch_social_pulse.py`), y luego amplía a plataformas regionales según el idioma y el país de la encuesta. Genera `evidence-brief.json` y `research-result.md` con preguntas recomendadas para entrevistas de seguimiento.
- Calcula cuotas enteras por temperamento y segmento (`plan_panel_quotas.py`), construye personas con `temperament`, `domain_context`, `behavioral_traits` y `answering_guidance`, y calibra las respuestas con argumentos cualitativos, variación entre secciones y diferenciación `X` frente a `X-1`.
- Exporta `responses.csv`, `responses.json`, libros de Excel con varias hojas (`survey-output.xlsx`), perfiles legibles de personas (`.md`, `.txt`, `.docx`, `.pdf`) e informes de comparación A/B (`--compare`).
- Admite rellenado en vivo mediante herramientas de navegador conectadas o `fill_google_form.py` (Playwright opcional). El modo navegador mantiene un registro duradero de confirmaciones, omite personas ya confirmadas al reanudar y se detiene ante envíos inciertos, CAPTCHA o pantallas de inicio de sesión.

## Estructura del repositorio

```text
persona-panel-builder/
├── .github/workflows/ci.yml
├── .gitignore
├── README.md
├── docs/
│   ├── README.md
│   ├── architecture-and-workflow/
│   ├── cli-reference/
│   ├── faq-and-ethics/
│   ├── how-to-install/
│   ├── i18n-readme/
│   └── user-guide/
├── examples/
│   └── demo-run/
├── tests/
│   ├── test_skill_scripts.py
│   └── test_form_filling.py
└── skills/
    └── persona-panel-builder/
        ├── SKILL.md
        ├── scripts/
        │   ├── fetch_social_pulse.py
        │   ├── parse_google_form.py
        │   ├── plan_panel_quotas.py
        │   ├── fill_google_form.py
        │   ├── validate_panel.py
        │   └── export_results.py
        ├── references/
        │   ├── intake-interview.md
        │   ├── social-pulse-researcher.md
        │   ├── research-playbook.md
        │   ├── persona-schema.md
        │   ├── browser-form-filling.md
        │   └── ethics-and-limits.md
        └── templates/
            ├── survey-schema.template.json
            └── persona-panel.template.json
```

## Instalación

### Con Skills CLI
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Configuración manual
Copia `skills/persona-panel-builder/` en la carpeta `.agents/skills/` de tu proyecto o en tu directorio global de skills (compatible con Antigravity, Cursor y Claude Code).

## Scripts auxiliares

```bash
# 1. Extraer preguntas de un Google Form público
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. Recopilar reseñas públicas y noticias en evidence-brief.json + research-result.md
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang es --country ES

#    O extraer tablas HTML estructuradas (p. ej., Wikipedia o estadísticas) de una URL pública
python skills/persona-panel-builder/scripts/fetch_social_pulse.py --url "<PUBLIC_STATS_URL>" --extract-tables

# 3. Validar la diversidad del panel de personas y la variación de respuestas
python skills/persona-panel-builder/scripts/validate_panel.py --panel persona-panel.json --expected-count 10

# 4. Exportar CSV, JSON y libro de Excel opcional (requiere openpyxl para .xlsx)
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```

## Ejecutar pruebas

```bash
python -m unittest discover -s tests -v
```

Las pruebas opcionales de regresión en navegador usan un formulario local de prueba y nunca envían datos a un Google Form real:

```bash
python -m pip install playwright
python -m playwright install chromium
# Define PERSONA_BROWSER_TESTS=1 y PERSONA_BROWSER_CHANNEL=chromium en tu terminal.
python -m unittest discover -s tests -p test_form_filling.py -v
```

Consulta la [referencia CLI](../cli-reference/validation-and-export.md#3-fill_google_formpy) para el auxiliar de Playwright y la [guía de recuperación del navegador](../../skills/persona-panel-builder/references/browser-form-filling.md) para errores de inicio en Windows, etiquetas Unicode y reglas de reanudación.

## Documentación

Las guías completas están en [docs/README.md](../README.md) (instalación, uso, arquitectura, opciones CLI y solución de problemas). Hay ejemplos de salida en [examples/demo-run/README.md](../../examples/demo-run/README.md).

## Uso ético y divulgación

Esta skill genera paneles sintéticos de encuestados basados en debates públicos de la web. Úsala para probar cuestionarios antes de publicarlos, prototipar UX y validar conceptos iniciales de producto. Etiqueta siempre los archivos exportados como encuestados sintéticos, no eludas CAPTCHA ni muros de inicio de sesión y no presentes datos sintéticos como respuestas humanas en estudios académicos, clínicos o regulados por comités de ética.