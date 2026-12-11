# Documentation Index

Welcome to the documentation for **persona-panel-builder**, an open-standard AI Agent Skill (`SKILL.md`) for building evidence-grounded respondent persona panels and synthesizing non-repetitive survey datasets.

## Documentation Structure

### 1. How to Install (`how-to-install/`)
- [Prerequisites](./how-to-install/prerequisites.md) - Python 3.10+, optional export libraries (`openpyxl`, `python-docx`, `reportlab`), and Browser Subagent / MCP setup.
- [Installation](./how-to-install/installation.md) - Setup via `npx skills add`, manual copy, GitHub Release archive, and local test verification.

### 2. User Guide (`user-guide/`)
- [Quick Start & Usage Guide](./user-guide/quick-start.md) - End-to-end walkthrough for prompts, interactive intake, no-data fallbacks, exports, and sequential Mode B form filling.
- [Public Demo Google Form](./user-guide/demo-form.md) - Ready-to-test 3-page, 30-question public sandbox Google Form.

### 3. Architecture & Workflow (`architecture-and-workflow/`)
- [Architecture](./architecture-and-workflow/architecture.md) - Two-Tier Platform Routing, calibration rubric, `X` vs `X-1` variance, and wording audit design.
- [Workflow](./architecture-and-workflow/workflow.md) - Visual 6-phase pipeline diagram and stage-by-stage breakdown.

### 4. CLI Reference (`cli-reference/`)
- [Ingestion & Research Scripts](./cli-reference/ingestion-and-research.md) - Flags and examples for `parse_google_form.py` and `fetch_social_pulse.py`.
- [Validation, Export & Form Filling Scripts](./cli-reference/validation-and-export.md) - Flags and examples for `validate_panel.py`, `export_results.py` (`--xlsx`, `--persona-*`, `--compare`), and `fill_google_form.py`.

### 5. FAQ & Ethics (`faq-and-ethics/`)
- [FAQ & Troubleshooting](./faq-and-ethics/faq-and-troubleshooting.md) - Common errors, DevTools/Mode B questions, sequential tabs, and Gmail rules.
- [Ethics & Disclosure](./faq-and-ethics/ethics-and-disclosure.md) - Synthetic data disclosure, PII redaction, and appropriate use boundaries.

### 6. Localized READMEs (`i18n-readme/`)
- [🇻🇳 Tiếng Việt](./i18n-readme/README.vi.md) • [🇨🇳 中文](./i18n-readme/README.zh-CN.md) • [🇧🇷 Português (Brasil)](./i18n-readme/README.pt-BR.md) • [🇯🇵 日本語](./i18n-readme/README.ja.md) • [🇷🇺 Русский](./i18n-readme/README.ru.md)
- [🇹🇭 ไทย](./i18n-readme/README.th.md) • [🇮🇷 فارسی](./i18n-readme/README.fa.md) • [🇮🇩 Indonesia](./i18n-readme/README.id.md) • [🇪🇸 Español](./i18n-readme/README.es.md) • [🇫🇷 Français](./i18n-readme/README.fr.md)
