# CLI Reference: Validation & Export Scripts

Scripts live in `skills/persona-panel-builder/scripts/` and run with Python 3.10+.

---

## 1. `validate_panel.py`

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

## 2. `export_results.py`

Exports `responses.csv` (UTF-8-BOM), `responses.json` (with soft scale distributions and `grounding_refs`), optional Excel workbooks (`survey-output.xlsx`), readable persona profile documents, and A/B comparison reports.

```bash
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx --persona-md --persona-txt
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
