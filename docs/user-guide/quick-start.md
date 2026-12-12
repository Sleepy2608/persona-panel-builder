# Quick start and usage guide

This guide walks through common ways to run `persona-panel-builder` with your coding agent.

## 1. Quick start prompts

### Analyze a Google Form and export CSV + Excel
> "Use `persona-panel-builder` on `<GOOGLE_FORM_URL>`. Research real user reviews in Vietnam, build `N = 20` grounded personas, synthesize consistent answers, and export `survey-output.xlsx`."

### Paste questions directly (no live form)
> "Use `persona-panel-builder` for these 8 SaaS pricing survey questions. Target US remote workers, `N = 15`, and export `research-result.md` + `responses.csv`."

### Grounded research and sequential auto-submit on Google Form
> "Use `persona-panel-builder` on `<GOOGLE_FORM_URL>`. Scan all questions first, brainstorm the target persona profile with me, then gather real reviews and fill + submit the form for `10` personas."

## 2. What happens in each step

1. The agent reads every section and question of the Google Form into `outputs/<run-name>/survey-schema.json` before searching online or building personas, checking for required Email fields or login prompts upfront. All generated files for that survey go into `outputs/<run-name>/` automatically, so you do not need to create folders manually.
2. If you have not specified sample size `N`, sentiment mix, target audience demographics, or delivery mode (Mode A, Mode B, or both), the agent asks a short set of clarifying questions before researching.
3. For research grounding, the agent replies in the language of your prompt and checks sources matched to that locale (or the survey's target country when different):
   - Tier 1 queries `web`/`google`, `reddit`, and `youtube` with the matched `--lang` and `--country` flags.
   - Tier 2 expands to `facebook`, `threads`, `instagram`, `twitter`/`X`, or regional forums for the matched locale.
   - Broad cross-platform sweeps across additional apps run only when you explicitly ask to search multiple platforms.
   - Results are saved to `evidence-brief.json` and `research-result.md` (with follow-up interview questions).
4. If online searches return too little real-world evidence, the agent stops at the No-Data Decision Gate and asks whether to fill using your percentage weights, generate `N` un-grounded random personas, or stop and return the search summary.
5. Next, the agent generates `N` distinct personas (`temperament`, `domain_context`, `behavioral_traits`, `answering_guidance`, `grounding_refs`, `evidence_snippets`) and validates diversity with `validate_panel.py`.
6. Finally, the agent delivers results in the chosen mode:
   - Mode A (default when live filling is not requested) exports `responses.csv`, `responses.json`, optional `survey-output.xlsx`, persona profiles (`personas-profile.md`/`.txt`/`.docx`/`.pdf`), and A/B comparison reports (`comparison-report.md`).
   - Mode B (confirmed live form filling) processes one persona at a time (`1..N`) with the connected browser subagent or the optional Playwright helper. It records submission state before clicking Submit, checks the confirmation screen, and closes the persona's isolated context before opening the next. Reuse the same `--run-dir` when resuming so confirmed personas are skipped and uncertain attempts stop the run. Execution stops immediately on CAPTCHA, mandatory login, or access/rate-limit gates.

## 3. Reusable browser filling and resume

The optional helper drives installed Chrome in an isolated context. After you approve the target URL, count, personas, and sending:

```bash
python -m pip install playwright
python -X utf8 skills/persona-panel-builder/scripts/fill_google_form.py \
  --schema outputs/<run-name>/survey-schema.json --panel outputs/<run-name>/persona-panel.json \
  --responses outputs/<run-name>/responses.json --run-dir outputs/<run-name>/browser-run \
  --channel chrome --record-video true --submit
```

Add `--headless` for background execution, `--record-video false` to capture screenshots only into `outputs/screenshots/` instead of videos in `outputs/videos/` (recommended for `N >= 25`), or `--limit 1` to process the next persona only. Each media folder maintains an auto-updated `README.md` log so you can delete old videos or screenshots safely without affecting survey datasets or `submission-log.json`. Repeat the command with the same run directory to resume. Without `--submit`, it fills and saves a preview without sending. Inputs stay unchanged; `submission-log.json` is the authoritative status record, and you can pass `--submission-log` to `export_results.py` to merge confirmed statuses into exported copies.

For grid questions, the parser retains each row's `text`, `entry_id`, `required` flag, and options. A grid answer maps row labels to option text, for example `{"Parser": "4 - Very Good", "Browser": "2 - Fair"}`. Re-parse older schemas that only contain the first row's entry ID.

Read [browser-form-filling.md](../../skills/persona-panel-builder/references/browser-form-filling.md) for supported question types, startup recovery, and uncertain-submission handling. Browser tooling can still fail because of host or access restrictions, so the helper stops with evidence instead of duplicating a submission.
