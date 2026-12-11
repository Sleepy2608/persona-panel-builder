# persona-panel-builder

An open-standard AI Agent Skill (`SKILL.md`) for building **evidence-grounded respondent persona panels** from real online user discussions, synthesizing consistent non-repetitive survey responses, and exporting structured CSV/JSON/Excel datasets or filling public survey forms via browser automation.

## Key Capabilities

- **Survey Ingestion**: Parses public Google Forms (`parse_google_form.py`), retaining all sections and grid rows with their entry IDs, or inspects web forms into a normalized `survey-schema.json`.
- **Real-World Grounding (`social-pulse-researcher`)**: Researches actual user reviews, complaints, and sentiment across global platforms (Reddit, YouTube, X/Twitter, Facebook, Google, Web, Instagram, Threads) with automatic country/language inference for regional forums. Exports a human-readable `research-result.md` with recommended follow-up interview questions.
- **Personality Inference & Anti-Repetition**: Infers `temperament`, `domain_context`, `behavioral_traits`, and `answering_guidance` from research evidence, and enforces **Rationale-First Scale Calibration**, cross-section differentiation, and **Adjacent-Respondent Variance (`X` vs `X-1`)**.
- **Flexible Export & Optional Browser Mode**: Exports `responses.csv`, `responses.json`, and optional multi-sheet Excel workbooks (`survey-output.xlsx`), or fills public forms through connected browser tools or `fill_google_form.py` (optional Playwright). Browser mode keeps a durable confirmation log, skips confirmed personas on resume, and stops on uncertain submissions, CAPTCHA or login/access gates.

## Repository Layout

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

### Via Skills CLI
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Manual Setup (Antigravity / Cursor / Claude Code)
Copy `skills/persona-panel-builder/` into your project's `.agents/skills/` directory (or your global agent skills folder).

## Helper Scripts Usage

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

## Running Tests

```bash
python -m unittest discover -s tests -v
```

Opt-in browser regression tests serve a local form fixture and make no live Google Form submissions:

```bash
python -m pip install playwright
python -m playwright install chromium
# Set PERSONA_BROWSER_TESTS=1 and PERSONA_BROWSER_CHANNEL=chromium in your shell.
python -m unittest discover -s tests -p test_form_filling.py -v
```

See [CLI reference](./docs/cli-reference/validation-and-export.md#3-fill_google_formpy) for the live browser helper and [browser recovery guide](./skills/persona-panel-builder/references/browser-form-filling.md) for Windows startup errors, Unicode controls and resume rules.

## Documentation

See [docs/README.md](./docs/README.md) for full installation options, user guide, architecture overview, CLI reference, and troubleshooting. Preview sample generated outputs in [examples/demo-run/README.md](./examples/demo-run/README.md).

## Ethical Use & Disclosure

This skill produces **synthetic, web-grounded respondent panels** intended for questionnaire pre-testing, UX prototyping, and exploratory product validation. Always label exported outputs as synthetic respondents, never bypass CAPTCHA or login walls, and do not submit synthetic data as human-collected evidence in formal academic, clinical, or IRB-regulated studies.
