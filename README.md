# persona-panel-builder

An open-standard AI Agent Skill (`SKILL.md`) for building **evidence-grounded respondent persona panels** from real online user discussions, synthesizing consistent non-repetitive survey responses, and exporting structured CSV/JSON/Excel datasets or filling public survey forms via browser automation.

## Key Capabilities

- **Survey Ingestion**: Parses public Google Forms (`parse_google_form.py`) or inspects web forms into a normalized `survey-schema.json`.
- **Real-World Grounding (`social-pulse-researcher`)**: Researches actual user reviews, complaints, and sentiment across global platforms (Reddit, YouTube, X/Twitter, Facebook, Google, Web, Instagram, Threads) with automatic country/language inference for regional forums. Exports a human-readable `research-result.md` with recommended follow-up interview questions.
- **Personality Inference & Anti-Repetition**: Infers `temperament`, `domain_context`, `behavioral_traits`, and `answering_guidance` from research evidence, and enforces **Rationale-First Scale Calibration**, cross-section differentiation, and **Adjacent-Respondent Variance (`X` vs `X-1`)**.
- **Flexible Export & Optional Browser Mode**: Exports `responses.csv`, `responses.json`, and optional multi-sheet Excel workbooks (`survey-output.xlsx`), or fills public forms via browser subagent with strict CAPTCHA/login hard-stop safeguards.

## Repository Layout

```text
persona-panel-builder/
├── .github/workflows/ci.yml
├── .gitignore
├── README.md
├── tests/
│   └── test_skill_scripts.py
└── skills/
    └── persona-panel-builder/
        ├── SKILL.md
        ├── scripts/
        │   ├── fetch_social_pulse.py
        │   ├── parse_google_form.py
        │   ├── validate_panel.py
        │   └── export_results.py
        ├── references/
        │   ├── social-pulse-researcher.md
        │   ├── research-playbook.md
        │   ├── persona-schema.md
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

## Documentation

See [docs/README.md](./docs/README.md) for full installation options, user guide, architecture overview, CLI reference, and troubleshooting. Preview sample generated outputs in [examples/demo-run/README.md](./examples/demo-run/README.md).

## Ethical Use & Disclosure

This skill produces **synthetic, web-grounded respondent panels** intended for questionnaire pre-testing, UX prototyping, and exploratory product validation. Always label exported outputs as synthetic respondents, never bypass CAPTCHA or login walls, and do not submit synthetic data as human-collected evidence in formal academic, clinical, or IRB-regulated studies.
