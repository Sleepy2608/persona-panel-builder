# Quick Start & Usage Guide

This guide walks through typical ways to use `persona-panel-builder` with your AI coding agent.

## 1. Quick Start Prompts

### Scenario A: Analyze a Google Form and Export CSV + Excel
> "Use `persona-panel-builder` on `<GOOGLE_FORM_URL>`. Research real user reviews in Vietnam, build `N = 20` grounded personas, synthesize consistent answers, and export `survey-output.xlsx`."

### Scenario B: Paste Questions Directly (No Live Form)
> "Use `persona-panel-builder` for these 8 SaaS pricing survey questions. Target US remote workers, `N = 15`, and export `research-result.md` + `responses.csv`."

### Scenario C: Grounded Research + Sequential Auto-Submit on Google Form
> "Use `persona-panel-builder` on `<GOOGLE_FORM_URL>`. Scan all questions first, brainstorm the target persona profile with me, then gather real reviews and fill + submit the form for `10` personas."

---

## 2. What Happens in Each Step

1. **Full Survey Scan First**: All sections and questions of the Google Form are extracted into `outputs/<run-name>/survey-schema.json` before any web search or persona generation starts (checking for required Email fields or login rules upfront). All generated files for that survey are stored automatically inside `outputs/<run-name>/` (users never need to create folders manually).
2. **Interactive Brainstorm (`/grill-me` Style)**: If you have not specified sample size `N`, dominant temperament (positive, critical, neutral, or full spectrum), or target customer demographics (age, occupation, gender, location), the agent interviews you concisely to lock in those parameters before researching.
3. **Real-World Grounding**:
   - By default, the agent replies in the language of your question and searches sources matched to that locale (or the survey's target country when explicitly different).
   - Tier 1 checks `web`/`google`, `reddit`, and `youtube` with the matched `--lang` and `--country` flags.
   - Tier 2 expands to `facebook`, `threads`, `instagram`, `twitter`/`X`, or regional forums for the matched locale.
   - Broad cross-platform sweeps across additional apps in the supported list run **only when you explicitly ask** to search multiple platforms.
   - Outputs `evidence-brief.json` and human-readable `research-result.md` (with **Recommended Follow-up Interview Questions**).
4. **No-Data Decision Gate**: If online searches return insufficient real-world evidence, the agent stops and asks you to choose:
   - **Option A**: Fill using your specified percentage weights.
   - **Option B**: Generate `N` random synthetic personas without web grounding.
   - **Option C**: Stop and return only the search summary.
5. **Persona Panel & Validation**: Generates `N` distinct personas (`temperament`, `domain_context`, `behavioral_traits`, `answering_guidance`, `grounding_refs`, `evidence_snippets`) and validates diversity with `validate_panel.py`.
6. **Export or Sequential Live Form Submission**:
   - **Mode A (Default when live filling is not requested)**: Generates `responses.csv`, `responses.json`, optional `survey-output.xlsx`, persona profiles (`personas-profile.md`/`.txt`/`.docx`/`.pdf`), and A/B comparison reports (`comparison-report.md`).
   - **Mode B (Confirmed Live Form Filling)**: Once the URL, count, and settings are confirmed, process **1 persona at a time** (`1..N`) with the connected browser subagent or the optional Playwright helper. Save submission state before clicking **Submit ("Gui" / "Submit")**, verify confirmation, and close the persona's isolated context before opening the next. Reuse the same `--run-dir` when resuming; confirmed personas are skipped and uncertain submissions stop the run. Stop immediately on CAPTCHA, mandatory login, or access/rate-limit gates.

---

## 3. Reusable Browser Filling and Resume

The optional helper uses installed Chrome in an isolated context. After the user has approved the target URL, count, personas, and sending:

```bash
python -m pip install playwright
python -X utf8 skills/persona-panel-builder/scripts/fill_google_form.py \
  --schema survey-schema.json --panel persona-panel.json \
  --responses responses.json --run-dir outputs/my-form-run \
  --channel chrome --submit
```

Add `--headless` for background execution, or `--limit 1` to process the next persona only. Repeat the command with the same run directory to resume. Without `--submit`, it fills and saves a preview without sending. Inputs stay unchanged; `submission-log.json` is the authoritative status record. Copy confirmed statuses from that log into export copies when needed.

For grid questions, the parser retains each row's `text`, `entry_id`, `required` flag, and options. A grid answer is an object mapping row labels to option text, for example `{"Parser": "4 - Very Good", "Browser": "2 - Fair"}`. Re-parse old schemas that only contain the first row's entry ID.

Read [browser-form-filling.md](../../skills/persona-panel-builder/references/browser-form-filling.md) for supported types, browser startup recovery, and uncertain-submission handling. Browser tooling can still fail because of host/runtime or access restrictions; the helper stops with evidence rather than silently duplicating a response.
