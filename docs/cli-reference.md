# CLI Reference

All helper scripts live in `skills/persona-panel-builder/scripts/` and run with Python 3.10+.

---

## 1. `parse_google_form.py`

Extracts questions, sections, required flags, options, and scale labels from a public Google Form URL (or local HTML file).

```bash
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json
```

| Flag | Description | Default |
| :--- | :--- | :--- |
| `url` | Public Google Form `viewform` URL | `""` |
| `--html-file` | Local HTML file for offline parsing/testing | `None` |
| `--output` | Output JSON schema path | `survey-schema.json` |

---

## 2. `fetch_social_pulse.py`

Fetches public discussions, reviews, news, and optional HTML data tables into `evidence-brief.json` and `research-result.md`.

```bash
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" \
  --lang en --country US --platforms reddit,youtube,news --limit 4 \
  --out-json evidence-brief.json --out-md research-result.md
```

Extract structured HTML tables (such as Wikipedia demographic/regional tables):

```bash
python skills/persona-panel-builder/scripts/fetch_social_pulse.py \
  --url "<PUBLIC_STATS_URL>" --extract-tables \
  --out-json evidence-brief.json --out-md research-result.md
```

| Flag | Description | Default |
| :--- | :--- | :--- |
| `query` | Topic search query | `""` |
| `--url` | Repeatable direct public URL (supports Reddit threads and web pages) | `[]` |
| `--lang` | Inferred language code (`en`, `vi`, `ja`, `ko`, `zh`, `th`, `id`) | `en` |
| `--country` | Optional 2-letter country code (`US`, `VN`, `JP`, `KR`, etc.) | Inferred from `--lang` |
| `--platforms` | Comma-separated sources: `reddit,youtube,news,hn` | `reddit,youtube,news` |
| `--limit` | Max items per platform | `4` |
| `--extract-tables` | Parse structured HTML `<table>` data from `--url` pages | `False` |
| `--out-json` | Output JSON path | `evidence-brief.json` |
| `--out-md` | Output Markdown report path | `research-result.md` |

---

## 3. `validate_panel.py`

Validates persona panel completeness, demographic/temperament diversity, adjacent `X` vs `X-1` Likert variance, and wording convergence.

```bash
python skills/persona-panel-builder/scripts/validate_panel.py \
  --panel persona-panel.json --expected-count 10 \
  --responses responses.json --schema survey-schema.json
```

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--panel` | Path to `persona-panel.json` or `.jsonl` (required) | - |
| `--expected-count` | Expected persona count `N` | `None` |
| `--responses` | Optional `responses.json` to validate answers and `X` vs `X-1` variance | `None` |
| `--schema` | Optional `survey-schema.json` for required-field and wording-audit checks | `None` |

---

## 4. `export_results.py`

Exports `responses.csv` (UTF-8-BOM), `responses.json` (with soft scale distributions), and an optional 4-sheet Excel workbook (`survey-output.xlsx`).

```bash
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--schema` | Path to `survey-schema.json` (required) | - |
| `--panel` | Path to `persona-panel.json` (required) | - |
| `--responses` | Path to `responses.json` (required) | - |
| `--evidence` | Optional `evidence-brief.json` for the `Research_Findings` sheet | `None` |
| `--out-dir` | Output directory | `outputs` |
| `--xlsx` | Generate `survey-output.xlsx` (requires `openpyxl`) | `False` |
| `--persona-md` | Generate `personas-profile.md` (persona personality cards & citations) | `False` |
| `--persona-txt` | Generate `personas-profile.txt` (plain-text persona profiles) | `False` |
| `--persona-docx` | Generate `personas-profile.docx` (requires `python-docx`) | `False` |
| `--persona-pdf` | Generate `personas-profile.pdf` (requires `reportlab`) | `False` |
| `--compare` | Optional Variant B `responses.json` to generate `comparison-report.md` and `AB_Comparison` sheet | `None` |
| `--label-a` | Display label for baseline `--responses` | `Variant A` |
| `--label-b` | Display label for challenger `--compare` | `Variant B` |
