# CLI Reference: Ingestion & Research Scripts

Scripts live in `skills/persona-panel-builder/scripts/` and run with Python 3.10+.

---

## 1. `parse_google_form.py`

Extracts questions, sections, required flags, options, scale labels, and every grid row's label, entry ID, required flag, and options from a public Google Form URL (or local HTML file). Grid answers use an object mapping row labels to choices; re-parse old first-row-only schemas before live filling.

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

Fetches public discussions, reviews, news, and optional HTML data tables into `evidence-brief.json` and `research-result.md` (with automatic PII redaction and sentiment breakdown).

```bash
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" \
  --extra-query "<SECOND_ANGLE>" --lang en --country US --platforms reddit,youtube,news \
  --limit 4 --out-json evidence-brief.json --out-md research-result.md
```

Extract structured HTML tables (such as Wikipedia demographic/regional tables):

```bash
python skills/persona-panel-builder/scripts/fetch_social_pulse.py \
  --url "<PUBLIC_STATS_URL>" --extract-tables \
  --out-json evidence-brief.json --out-md research-result.md
```

| Flag | Description | Default |
| :--- | :--- | :--- |
| `query` | Primary topic search query | `""` |
| `--extra-query` | Additional research angle query (repeatable) | `[]` |
| `--url` | Repeatable direct public URL (supports Reddit threads and web pages) | `[]` |
| `--lang` | Inferred language code (`en`, `vi`, `ja`, `ko`, `zh`, `th`, `id`) | `en` |
| `--country` | Optional 2-letter country code (`US`, `VN`, `JP`, `KR`, etc.) | Inferred from `--lang` |
| `--platforms` | Comma-separated sources: `reddit,youtube,news,hn` | `reddit,youtube,news` |
| `--limit` | Max items per platform per page | `4` |
| `--pages` | Number of Reddit search pages to paginate | `1` |
| `--time-filter` | Reddit time window (`all`, `year`, `month`, `week`) | `all` |
| `--comments-per-post` | Number of Reddit threads to fetch top comments for | `3` |
| `--yt-transcripts` | Number of YouTube videos to fetch caption transcripts for | `2` |
| `--delay` | Polite delay in seconds between requests (`0` to disable) | `1.0` |
| `--min-text-len` | Drop empty/stub items shorter than N chars with 0 comments/tables | `0` |
| `--max-age-days` | Drop items older than N days when `published_at` is known (`0` = off) | `0` |
| `--include-promo` | Keep sponsored/promo/affiliate items instead of filtering them | `False` |
| `--schema` | Optional `survey-schema.json` to compute per-section coverage gaps | `None` |
| `--extract-tables` | Parse structured HTML `<table>` data from `--url` pages | `False` |
| `--merge` | Merge with existing `--out-json` items and deduplicate by URL | `False` |
| `--out-json` | Output JSON path | `evidence-brief.json` |
| `--out-md` | Output Markdown report path | `research-result.md` |
