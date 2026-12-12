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
| `--submission-log` | Optional `submission-log.json` from `fill_google_form.py` to merge confirmed statuses | `None` |
| `--out-dir` | Output directory | `outputs` |
| `--xlsx` | Generate `survey-output.xlsx` (requires `openpyxl`) | `False` |
| `--persona-md` | Generate `personas-profile.md` (persona personality cards & citations) | `False` |
| `--persona-txt` | Generate `personas-profile.txt` (plain-text persona profiles) | `False` |
| `--persona-docx` | Generate `personas-profile.docx` (requires `python-docx`) | `False` |
| `--persona-pdf` | Generate `personas-profile.pdf` (requires `reportlab`) | `False` |
| `--compare` | Optional Variant B `responses.json` to generate `comparison-report.md` and `AB_Comparison` sheet | `None` |
| `--label-a` | Display label for baseline `--responses` | `Variant A` |
| `--label-b` | Display label for challenger `--compare` | `Variant B` |

---

## 3. `fill_google_form.py`

Fills a public Google Form using optional Playwright and an installed browser. Supports radio, dropdown, checkbox, scale, single-choice grid, short text, and paragraph questions. Unrecognized layouts, branching, or unsupported types require browser inspection. Without `--submit` it saves a preview; with user authorization and `--submit` it sends sequentially and saves explicit confirmations.

```bash
python -X utf8 skills/persona-panel-builder/scripts/fill_google_form.py \
  --schema outputs/<run-name>/survey-schema.json --panel outputs/<run-name>/persona-panel.json \
  --responses outputs/<run-name>/responses.json --run-dir outputs/<run-name>/browser-run \
  --channel chrome --record-video true --submit
```

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--schema` | Schema including the public HTTPS Google Forms `/viewform` URL | Required |
| `--panel` | JSON persona list or object with `personas` | Required |
| `--responses` | JSON response list or object with `responses` | Required |
| `--run-dir` | Durable `submission-log.json` directory; reuse on every resume | Required |
| `--channel` | `chrome`, `msedge`, or an installed Playwright `chromium` | `chrome` |
| `--headless` | Run without a visible browser window | `False` |
| `--submit` | Submit the approved panel rather than previewing | `False` |
| `--limit` | Maximum unconfirmed personas in this invocation | All remaining |
| `--delay` | Seconds between sequential submissions | `2.0` |
| `--record-video` | `true` records `.webm` videos to `--video-dir`; `false` saves screenshots only to `--screenshot-dir` | `true` |
| `--video-dir` | Directory for recorded videos and auto-updated `README.md` cleanup log | `outputs/videos` |
| `--screenshot-dir` | Directory for captured screenshots and auto-updated `README.md` cleanup log | `outputs/screenshots` |

The helper does not rewrite schema, panel, or response files. Read final statuses from `submission-log.json` before exporting. It refuses changed inputs, concurrent invocations, already-submitted input personas missing from its log, and unresolved `submitting`/`uncertain` attempts. See [browser-form-filling.md](../../skills/persona-panel-builder/references/browser-form-filling.md).

---

## 4. `plan_panel_quotas.py`

Computes exact integer temperament (`agreeable`, `neutral_pragmatic`, `demanding`) and segment quotas summing to `N` from `evidence-brief.json` using the Largest Remainder Method, plus reports the capped evidence post budget `min(max(N * 2, 12), 40)`.

```bash
python skills/persona-panel-builder/scripts/plan_panel_quotas.py \
  --evidence evidence-brief.json --count 20 --output panel-quotas.json
```

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--evidence` | Path to `evidence-brief.json` (required) | - |
| `--count` | Target respondent count `N` (required) | - |
| `--min-demanding-ratio` | Minimum critical/demanding share when `N >= 5` | `0.1` |
| `--output` | Output JSON quota plan path | `panel-quotas.json` |
