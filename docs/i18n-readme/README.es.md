<div align="center">

<img src="../../assets/icon.png" alt="Persona Panel Builder icon" width="96" height="96" />

# Persona Panel Builder

Crea perfiles de encuestados basados en conversaciones públicas reales, sintetiza datos de encuestas sin repeticiones y exporta CSV, JSON, Excel o perfiles de personas.

Funciona con Antigravity, Cursor y Claude Code (`SKILL.md`), con rellenado secuencial opcional de Google Forms mediante automatización del navegador.

[![Release](https://img.shields.io/github/v/tag/Sleepy2608/persona-panel-builder?label=release)](https://github.com/Sleepy2608/persona-panel-builder/tags) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-6f42c1)](../../skills/persona-panel-builder/SKILL.md) [![License: MIT](https://img.shields.io/github/license/Sleepy2608/persona-panel-builder)](../../LICENSE)

[Instalación](#instalación) • [Prompts rápidos](#prompts-rápidos) • [Fuentes compatibles](#fuentes-compatibles) • [Documentación](../README.md) • [Ejemplos de salida](../../examples/demo-outputs/README.md)

[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

</div>

## ¿Qué hace?

- Escanea todas las páginas, secciones y filas de cuadrícula de un Google Form antes de generar respuestas.
- Reúne reseñas, quejas y opiniones de Reddit, YouTube, noticias y plataformas locales en tu idioma objetivo, con enlaces a las fuentes.
- Crea perfiles de encuestados con actitudes y hábitos distintos para evitar puntuaciones repetitivas.
- Guarda las respuestas y fuentes en CSV, JSON, libros de Excel con varias hojas, perfiles legibles (`.md`, `.txt`, `.docx`, `.pdf`) e informes comparativos A/B.
- Completa y envía Google Forms públicos una persona a la vez en el navegador cuando se solicita, manteniendo un registro para reanudar y deteniéndose ante CAPTCHAs o pantallas de acceso.

## Estructura del repositorio

```text
persona-panel-builder/
├── .github/workflows/ci.yml
├── .gitignore
├── README.md
├── assets/
├── docs/
│   ├── README.md
│   ├── architecture-and-workflow/
│   ├── cli-reference/
│   ├── faq-and-ethics/
│   ├── how-to-install/
│   ├── i18n-readme/
│   └── user-guide/
├── examples/
│   ├── demo-outputs/
│   └── demo-videos/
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
Instala de forma global para todos los agentes compatibles (Antigravity, Cursor, Claude Code, Codex, Gemini CLI, GitHub Copilot, Windsurf):
```bash
npx skills add Sleepy2608/persona-panel-builder --global --agent '*'
```

Omite `--global` para instalarlo solo en el proyecto actual:
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Configuración manual
Copia `skills/persona-panel-builder/` en la carpeta `.agents/skills/` de tu proyecto o en tu directorio global de skills (`~/.gemini/config/skills/persona-panel-builder/` para Antigravity, `~/.claude/skills/persona-panel-builder/` para Claude Code).

## Prompts rápidos

Pega cualquiera de estos prompts en Antigravity, Cursor o Claude Code tras instalar la skill:

Investigación y exportación a Excel:
> Usa `persona-panel-builder` en `<GOOGLE_FORM_URL>`. Investiga reseñas reales de usuarios, crea `20` personas fundamentadas y exporta `survey-output.xlsx` junto con `personas-profile.md`.

Rellenado secuencial en vivo (Mode B):
> Usa `persona-panel-builder` en `<GOOGLE_FORM_URL>`. Escanea todas las preguntas primero, confirma el perfil objetivo conmigo y luego rellena y envía el formulario para `10` personas, una pestaña a la vez.

Prueba A/B de precios:
> Usa `persona-panel-builder` con estas preguntas para comparar el plan Mensual de $19 frente al Anual de $12/mes en `15` personas fundamentadas y generar `comparison-report.md`.

## Fuentes compatibles

| Fuente / Modo | Nivel | Qué aporta | Requisitos |
| :--- | :--- | :--- | :--- |
| **Reddit** | `default` | Hilos públicos de búsqueda y comentarios destacados | Ninguno (Python stdlib) |
| **YouTube** | `default` | Búsqueda pública de vídeos y transcripciones de subtítulos | Ninguno (Python stdlib) |
| **Google News RSS** | `default` | Noticias localizadas por `--lang` y `--country` | Ninguno (Python stdlib) |
| **Hacker News & Web URLs** | `default` | Debates tecnológicos, texto web y tablas HTML (`--extract-tables`) | Ninguno (Python stdlib) |
| **Facebook, Threads, Instagram, X** | `locale` | Opinión social vía `search_web` y respaldo de navegador | Herramienta web/navegador del host |
| **VOZ, TinhTe, Reddit (`vi/VN`)** | `locale` | Debates vietnamitas de tecnología, consumo y viajes | Herramienta web/navegador del host |
| **Xiaohongshu, Bilibili, Zhihu (`zh/CN`)** | `locale` | Reseñas chinas de estilo de vida, productos y tecnología | Herramienta web/navegador del host |
| **Kakaku, Yahoo! Chiebukuro, note (`ja/JP`)** | `locale` | Valoraciones de productos, preguntas y reseñas japonesas | Herramienta web/navegador del host |
| **Pantip, Wongnai, Kaskus (`th/TH`, `id/ID`)** | `locale` | Foros de consumo y reseñas gastronómicas de Tailandia e Indonesia | Herramienta web/navegador del host |
| **Habr, Pikabu, local web (`ru/RU`, `fa/IR`)** | `locale` | Debates de tecnología y consumo en ruso y persa | Herramienta web/navegador del host |
| **Reclame AQUI, Forocoches, Trustpilot (`pt-BR`, `es`, `fr`)** | `locale` | Reseñas de consumidores en portugués, español y francés | Herramienta web/navegador del host |
| **Google Forms (Mode B)** | `optional` | Rellenado secuencial 1 a 1 con registro de reanudación | Antigravity Browser o Playwright |

> Por defecto, la skill responde en el mismo idioma de tu consulta y busca solo en las fuentes `default` más la fila `locale` correspondiente. Las búsquedas amplias en otras aplicaciones de esta tabla se ejecutan solo cuando solicitas explícitamente consultar varias plataformas.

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

Las guías completas están en [docs/README.md](../README.md) (instalación, uso, arquitectura, opciones CLI y solución de problemas). Hay ejemplos de salida en [examples/demo-outputs/README.md](../../examples/demo-outputs/README.md).

## Videos de demostración y rutas de guardado (`demo-videos-readme`)

Consulta el original en inglés en [examples/demo-videos/README.md](../../examples/demo-videos/README.md).

### Video de demostración

> [!TIP]
> Hay un video completo que muestra la skill en acción en esta misma carpeta: [`examples/demo-videos/skill_demo.mp4`](../../examples/demo-videos/skill_demo.mp4).

### Enlace probado

```text
https://docs.google.com/forms/d/e/1FAIpQLSfxAlB0jLElECWVktdc6EEMx3WolrTxQtpy_ZUy3Zzyqpbzsw/viewform
```

> [!NOTE]
> Usa este formulario únicamente para demostraciones en video; no envíes datos reales de encuestas.

### Prompt de ejemplo

```text
Fill this survey {survey link} using [persona-panel-builder](slashCommand;persona-panel-builder)
```

> Usa un comando de barra (`/`) para que el agente encuentre la skill directamente, y reemplaza `{survey link}` con la URL de tu formulario de destino (Google Forms, Typeform, etc.).

### ¿Dónde se guardan las salidas de video?

#### 1. Videos grabados por `persona-panel-builder` (`fill_google_form.py`)

Las grabaciones se guardan en el directorio desde donde ejecutas el comando:

- Con un workspace abierto: `<project-root>/outputs/videos/<run-name>/` (con un registro de limpieza en `<project-root>/outputs/videos/README.md`)
- Sin workspace abierto (directorio scratch de Antigravity):
  - Windows: `C:\Users\<Username>\.gemini\antigravity\scratch\<project-name>\outputs\videos\<run-name>\`
  - macOS / Linux: `~/.gemini/antigravity/scratch/<project-name>/outputs/videos/<run-name>/`

Pasa `--video-dir <path>` para guardar en otro lugar, o `--record-video false` para guardar solo capturas de pantalla PNG en `outputs/screenshots/<run-name>/`.

#### 2. Rutas predeterminadas de grabación de pantalla (SO y herramientas comunes)

| Herramienta | Ruta predeterminada |
| :--- | :--- |
| Windows 11 Snipping Tool | `C:\Users\<Username>\Videos\Screen Recordings\` |
| Windows Xbox Game Bar (`Win + Alt + R`) | `C:\Users\<Username>\Videos\Captures\` |
| OBS Studio (Windows) | `C:\Users\<Username>\Videos\` |
| OBS Studio (macOS) | `~/Movies/` |
| macOS (`Cmd + Shift + 5` / QuickTime) | `~/Desktop/` (o `~/Movies/`) |
| Bandicam | `C:\Users\<Username>\Documents\Bandicam\` |
| ShareX | `C:\Users\<Username>\Documents\ShareX\Screenshots\<YYYY-MM>\` |

## Uso ético y divulgación

Esta skill genera paneles sintéticos de encuestados basados en debates públicos de la web. Úsala para probar cuestionarios antes de publicarlos, prototipar UX y validar conceptos iniciales de producto. Etiqueta siempre los archivos exportados como encuestados sintéticos, no eludas CAPTCHA ni muros de inicio de sesión y no presentes datos sintéticos como respuestas humanas en estudios académicos, clínicos o regulados por comités de ética.

## Licencia

Este proyecto se distribuye bajo la licencia MIT. Consulta [LICENSE](../../LICENSE) para más detalles.