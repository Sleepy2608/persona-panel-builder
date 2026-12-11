<div align="center">

# Persona Panel Builder

**Build respondent personas grounded in real public discussions, synthesize non-repetitive survey data, and export CSV, JSON, Excel, or persona profiles.**

**Works with Antigravity, Cursor, and Claude Code (`SKILL.md`), with optional sequential Google Form filling via browser automation.**

[![Release](https://img.shields.io/github/v/tag/Sleepy2608/persona-panel-builder?label=release)](https://github.com/Sleepy2608/persona-panel-builder/tags) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-6f42c1)](./skills/persona-panel-builder/SKILL.md) [![License: MIT](https://img.shields.io/github/license/Sleepy2608/persona-panel-builder)](./LICENSE)

[Installation](#installation) • [Helper Scripts](#helper-scripts) • [Documentation](./docs/README.md) • [Demo Outputs](./examples/demo-run/README.md)

[🇻🇳 Tiếng Việt](./docs/i18n-readme/README.vi.md) • [🇨🇳 中文](./docs/i18n-readme/README.zh-CN.md) • [🇧🇷 Português (Brasil)](./docs/i18n-readme/README.pt-BR.md) • [🇯🇵 日本語](./docs/i18n-readme/README.ja.md) • [🇷🇺 Русский](./docs/i18n-readme/README.ru.md) • [🇹🇭 ไทย](./docs/i18n-readme/README.th.md) • [🇮🇷 فارسی](./docs/i18n-readme/README.fa.md) • [🇮🇩 Indonesia](./docs/i18n-readme/README.id.md) • [🇪🇸 Español](./docs/i18n-readme/README.es.md) • [🇫🇷 Français](./docs/i18n-readme/README.fr.md)

</div>

## What it does

- Reads public Google Forms with `parse_google_form.py`, keeping all sections and every grid row's entry ID, or inspects web forms into `survey-schema.json`.
- Gathers real reviews, complaints, and sentiment from Reddit, YouTube, news, Hacker News, and web pages (`fetch_social_pulse.py`), then expands to regional platforms based on the survey's language and country. Outputs `evidence-brief.json` and `research-result.md` with follow-up interview questions.
- Computes integer temperament and segment quotas (`plan_panel_quotas.py`), builds personas with `temperament`, `domain_context`, `behavioral_traits`, and `answering_guidance`, and calibrates answers with qualitative rationales, cross-section variation, and `X` vs `X-1` differentiation.
- Exports `responses.csv`, `responses.json`, multi-sheet `survey-output.xlsx`, readable persona profiles (`.md`, `.txt`, `.docx`, `.pdf`), and A/B comparison reports (`--compare`).
- Supports live form filling through connected browser tools or `fill_google_form.py` (optional Playwright). Browser runs keep a durable confirmation log, skip confirmed personas on resume, and stop on uncertain submissions, CAPTCHA, or login walls.

## Repository layout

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

## Installation

### Skills CLI
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Manual setup
Copy `skills/persona-panel-builder/` into your project's `.agents/skills/` folder or your global agent skills directory (works with Antigravity, Cursor, and Claude Code).

## Helper scripts

```bash
# 1. Extract questions from a public Google Form
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. Fetch public social reviews & news into evidence-brief.json + research-result.md
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang en --country US

#    Or extract structured HTML tables (e.g., Wikipedia/census stats) from a public URL
python skills/persona-panel-builder/scripts/fetch_social_pulse.py --url "<PUBLIC_STATS_URL>" --extract-tables

# 3. Validate generated persona panel diversity & response variance
python skills/persona-panel-builder/scripts/validate_panel.py --panel persona-panel.json --expected-count 10

# 4. Export CSV, JSON, and optional Excel workbook (requires openpyxl for .xlsx)
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```

## Running tests

```bash
python -m unittest discover -s tests -v
```

Opt-in browser regression tests run against a local form fixture and never touch a live Google Form:

```bash
python -m pip install playwright
python -m playwright install chromium
# Set PERSONA_BROWSER_TESTS=1 and PERSONA_BROWSER_CHANNEL=chromium in your shell.
python -m unittest discover -s tests -p test_form_filling.py -v
```

Read the [CLI reference](./docs/cli-reference/validation-and-export.md#3-fill_google_formpy) for the Playwright helper, and the [browser recovery guide](./skills/persona-panel-builder/references/browser-form-filling.md) for Windows startup errors, Unicode labels, and resume rules.

## Documentation

Full guides live in [docs/README.md](./docs/README.md) (installation, usage, architecture, CLI flags, and troubleshooting). Sample outputs are in [examples/demo-run/README.md](./examples/demo-run/README.md).

## Ethical use and disclosure

This skill generates synthetic respondent panels grounded in public web discussions. Use it for questionnaire pre-testing, UX prototyping, and early product validation. Label exported files as synthetic respondents, do not bypass CAPTCHA or login walls, and do not submit synthetic data as human responses in academic, clinical, or IRB-regulated studies.
