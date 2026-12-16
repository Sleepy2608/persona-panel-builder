<div align="center">

<img src="./assets/icon.png" alt="Persona Panel Builder icon" width="96" height="96" />

# Persona Panel Builder

Build respondent personas from real public discussions, generate non-repetitive survey data, and export CSV, JSON, Excel, or persona profiles.

Works with Antigravity, Cursor, and Claude Code (`SKILL.md`), with optional sequential Google Form filling through a browser.

[![Release](https://img.shields.io/github/v/tag/Sleepy2608/persona-panel-builder?label=release)](https://github.com/Sleepy2608/persona-panel-builder/tags) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-6f42c1)](./skills/persona-panel-builder/SKILL.md) [![License: MIT](https://img.shields.io/github/license/Sleepy2608/persona-panel-builder)](./LICENSE)

[Installation](#installation) • [Quick prompts](#quick-prompts) • [Supported sources](#supported-sources) • [Documentation](./docs/README.md) • [Demo outputs](./examples/demo-outputs/README.md)

[🇻🇳 Tiếng Việt](./docs/i18n-readme/README.vi.md) • [🇨🇳 中文](./docs/i18n-readme/README.zh-CN.md) • [🇧🇷 Português (Brasil)](./docs/i18n-readme/README.pt-BR.md) • [🇯🇵 日本語](./docs/i18n-readme/README.ja.md) • [🇷🇺 Русский](./docs/i18n-readme/README.ru.md) • [🇹🇭 ไทย](./docs/i18n-readme/README.th.md) • [🇮🇷 فارسی](./docs/i18n-readme/README.fa.md) • [🇮🇩 Indonesia](./docs/i18n-readme/README.id.md) • [🇪🇸 Español](./docs/i18n-readme/README.es.md) • [🇫🇷 Français](./docs/i18n-readme/README.fr.md)

</div>

## What does it do?

- Scans every page, section, and grid row of a Google Form before generating any answers.
- Collects user reviews, complaints, and sentiment from Reddit, YouTube, news, and local platforms in your target language, with source links attached.
- Builds distinct respondent profiles with varied attitudes and habits so ratings do not repeat across rows.
- Saves responses and cited research into CSV, JSON, multi-sheet Excel workbooks, readable persona profiles (`.md`, `.txt`, `.docx`, `.pdf`), and A/B comparison reports.
- Fills and submits public Google Forms one persona at a time in the browser when requested, keeping a resume log and stopping at CAPTCHAs or login screens.

## Demo

<video src="./examples/demo-videos/skill_demo.mp4" controls width="100%"></video>

If the embedded player does not load in your viewer, open [`examples/demo-videos/skill_demo.mp4`](./examples/demo-videos/skill_demo.mp4) or see [examples/demo-videos/README.md](./examples/demo-videos/README.md).

## Repository layout

```text
persona-panel-builder/
├── .github/workflows/ci.yml
├── .gitignore
├── README.md
├── assets/
│   ├── icon.png
│   ├── icon-square.png
│   ├── icon-180.png
│   └── favicon.ico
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

## Installation

### Skills CLI
Install globally across supported agents (Antigravity, Cursor, Claude Code, Codex, Gemini CLI, GitHub Copilot, Windsurf):
```bash
npx skills add Sleepy2608/persona-panel-builder --global --agent '*'
```

Omit `--global` to install only for the current project:
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Manual setup
Copy `skills/persona-panel-builder/` into your project's `.agents/skills/` folder or your global agent skills directory (`~/.gemini/config/skills/persona-panel-builder/` for Antigravity, `~/.claude/skills/persona-panel-builder/` for Claude Code).

## Quick prompts

Paste any of these into Antigravity, Cursor, or Claude Code after installing the skill:

Research and Excel export:
> Use `persona-panel-builder` on `<GOOGLE_FORM_URL>`. Research real user reviews, build `20` grounded personas, and export `survey-output.xlsx` with `personas-profile.md`.

Sequential live form filling (Mode B):
> Use `persona-panel-builder` on `<GOOGLE_FORM_URL>`. Scan all questions first, confirm the target profile with me, then fill and submit for `10` personas one tab at a time.

A/B pricing test:
> Use `persona-panel-builder` on these survey questions to compare Monthly $19 vs. Annual $12/mo across `15` grounded personas and output `comparison-report.md`.

## Supported sources

| Source / Mode | Tier | What it provides | Requirements |
| :--- | :--- | :--- | :--- |
| **Reddit** | `default` | Public search threads and top comments | Nothing (Python stdlib) |
| **YouTube** | `default` | Public video search and caption transcripts | Nothing (Python stdlib) |
| **Google News RSS** | `default` | Localized news articles by `--lang` and `--country` | Nothing (Python stdlib) |
| **Hacker News & Web URLs** | `default` | Tech discussions, page text, and HTML tables (`--extract-tables`) | Nothing (Python stdlib) |
| **Facebook, Threads, Instagram, X** | `locale` | Social sentiment via `search_web` and browser fallback | Host web/browser tool |
| **VOZ, TinhTe, Reddit (`vi/VN`)** | `locale` | Vietnamese tech, consumer, and travel discussions | Host web/browser tool |
| **Xiaohongshu, Bilibili, Zhihu (`zh/CN`)** | `locale` | Chinese lifestyle, product reviews, and tech threads | Host web/browser tool |
| **Kakaku, Yahoo! Chiebukuro, note (`ja/JP`)** | `locale` | Japanese product ratings, Q&A, and user reviews | Host web/browser tool |
| **Pantip, Wongnai, Kaskus (`th/TH`, `id/ID`)** | `locale` | Thai and Indonesian consumer forums and F&B reviews | Host web/browser tool |
| **Habr, Pikabu, local web (`ru/RU`, `fa/IR`)** | `locale` | Russian and Persian tech/consumer discussions | Host web/browser tool |
| **Reclame AQUI, Forocoches, Trustpilot (`pt-BR`, `es`, `fr`)** | `locale` | Portuguese, Spanish, and French consumer reviews | Host web/browser tool |
| **Google Forms (Mode B)** | `optional` | Sequential 1-by-1 live form filling with resume log | Antigravity Browser or Playwright |

> By default, the skill replies in the language you ask in and runs research on `default` sources plus the matching `locale` row only. Broad cross-platform sweeps across additional apps in this table run only when you explicitly ask to search multiple platforms.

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

Full guides live in [docs/README.md](./docs/README.md) (installation, usage, architecture, CLI flags, and troubleshooting). Sample outputs are in [examples/demo-outputs/README.md](./examples/demo-outputs/README.md), and demo videos (including [skill_demo.mp4](./examples/demo-videos/skill_demo.mp4)) are in [examples/demo-videos/README.md](./examples/demo-videos/README.md).

## Ethical use and disclosure

This skill generates synthetic respondent panels grounded in public web discussions. Use it for questionnaire pre-testing, UX prototyping, and early product validation. Label exported files as synthetic respondents, do not bypass CAPTCHA or login walls, and do not submit synthetic data as human responses in academic, clinical, or IRB-regulated studies.

## License

This project is licensed under the MIT License. See [LICENSE](./LICENSE) for details.
