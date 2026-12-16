---
name: persona-panel-builder
description: >-
  Build grounded respondent persona panels from real-world social reviews and web
  research, synthesize consistent non-repetitive survey responses, export CSV/JSON/Excel
  datasets, or optionally fill public survey forms via browser. Use when the user asks to
  generate realistic survey respondents, run synthetic consumer/user research, ground a
  questionnaire in real online discussions, or fill out a Google Form/survey using
  researched personas.
license: MIT
metadata:
  author: persona-panel-builder
  version: "1.1.2"
---

# Persona Panel Builder

Create realistic, evidence-backed respondent panels and survey datasets grounded in real online user discussions rather than generic LLM guesses.

## Inputs to Confirm

Gather or infer these inputs from the user request (or run Phase 1.5 Interactive Brainstorm after scanning the form if unspecified):
- **Survey source**: A public Google Form URL (`/viewform`), another survey URL, or a pasted list of questions/sections. When the user says the link is in the project, search README, docs and project files before asking them for it; distinguish a documented sandbox from example placeholders.
- **Sample size (`N`)**: Number of respondent personas to generate/submit (ask in Phase 1.5 if unspecified; default `10` only when the user asks to proceed with defaults).
- **Temperament & target audience**: Desired attitude mix (positive, critical, neutral, or full spectrum) and demographic focus (age, occupation, gender, location).
- **Email handling (when form requires email)**: User-provided `N` secondary emails, or user-approved synthetic persona-name emails (`fullname{suffix}@gmail.com`) for plain email text fields.
- **Delivery mode**:
  - **Dataset Export (default when live filling is not requested)**: `research-result.md`, `responses.csv`, `responses.json`, and optional `survey-output.xlsx` (Excel workbook).
  - **Live Form Filling (Mode B)**: Automatically fill and submit the web form sequentially (`1..N`) via the browser subagent once the user confirms all parameters.

## Run Directory Convention

Store every intermediate and final file for a survey run inside a single auto-created directory `outputs/<run-name>/` (for example `outputs/coffee-survey-2026-12-12/`, or a folder chosen by the user):
- Users do not need to create folders manually; all helper scripts auto-create parent directories.
- Keeping every artifact inside `outputs/<run-name>/` (with Mode B submission logs inside `outputs/<run-name>/browser-run/`, recorded Playwright videos in `outputs/videos/<run-name>/` plus `outputs/videos/README.md`, and screenshots in `outputs/screenshots/<run-name>/` plus `outputs/screenshots/README.md`) keeps the project root clean, prevents different surveys from overwriting each other, lets users delete old media safely, and stays excluded by `.gitignore`.

---

## Language Mirroring & Locale-Matched Sourcing

Always apply these rules automatically on every request:
1. **Reply in the User's Language**: Detect the language of the user's question/prompt and write all conversation replies, Phase 1.5 intake questions, `research-result.md`, and final summaries in that same language (unless the user explicitly asks for another output language). Note: synthesized answers inside the survey dataset or live form still follow the survey form's own language.
2. **Ground Answers in That Locale's Platforms & Sources**: Use the user's prompt language (alongside any explicit country, currency, or place cues in the survey) to determine the active `--lang` and `--country`, search with native-language keywords, and prioritize the local platforms and sources mapped to that language/region in [social-pulse-researcher.md](./references/social-pulse-researcher.md) and [research-playbook.md](./references/research-playbook.md). If the user asks in Language A about a survey targeting Country/Language B, reply to the user in Language A while sourcing evidence from Country/Language B's platforms.
3. **Keep Scope Focused by Default**: Combine Tier 1 baseline sources with the matched locale's platforms/sources only; do not sweep unrelated apps across other regions unless the user explicitly asks to search across multiple platforms.

---

## Workflow

### Phase 1: Full Survey Scan & Schema Extraction

Always scan **every question across all sections/pages** of the form before running web research or generating personas:

1. If the user provides a public Google Form URL, extract the complete structure first into `outputs/<run-name>/survey-schema.json`:
   ```bash
   python scripts/parse_google_form.py "<FORM_URL>" --output outputs/<run-name>/survey-schema.json
   ```
2. The parser reads section breaks from public Google Forms, including multi-page forms. If extraction fails, types are unsupported, or branching differs from the schema, inspect the entire form read-only with the connected browser and map every question to [survey-schema.template.json](./templates/survey-schema.template.json).
3. If the user pastes questions directly in chat, normalize all of them into `survey-schema.json` with `question_id`, `section`, `text`, `type`, `required`, `polarity`, and `options`.
4. Check during the scan whether the form includes a required Email field, records per-account history, or requires Google Sign-in.
5. Grid questions must include every row's label, `entry_id`, `required` flag and options. Answers map row labels to choices; never represent a grid as only its first entry. An optional Google sign-in banner for saving progress does not itself require login.

### Phase 1.5: Interactive Parameter Brainstorm (`/grill-me` Style)

After completing the full question scan in Phase 1, read [intake-interview.md](./references/intake-interview.md). If the user has not yet specified respondent count, sentiment balance, or target demographics, ask concise, plain-language questions before starting Phase 2:

1. **Respondent Count (`N`)**: Ask how many respondents need to fill out the survey.
2. **Review & Sentiment Balance**: Ask which review mix the user wants:
   - Mostly positive reviews (`agreeable` majority)
   - Mostly negative/critical reviews (`demanding` majority)
   - A mix of positive, negative, and neutral opinions
   - Custom percentages chosen by the user (e.g., `60%` positive, `25%` negative, `15%` neutral)
   - **Top-Comment & Citation Rule**: When a percentage split is chosen, collect from the top comments first and work downward until each bucket reaches its target share. Always attach the exact URL where each selected comment was read (`grounding_refs` and `evidence_snippets`).
3. **Target Audience & Demographic Quotas**: Ask who the primary respondents are (age bands, occupations, gender split, city/country) and whether any group needs an explicit `%` quota.
4. **Familiarity, Recency & Tone**: Clarify how many respondents should be active users vs. occasional/skeptical users, whether to prioritize recent discussions (e.g., last 6-12 months) or specific links, and how brief or detailed open-ended replies should be.
5. **Delivery Mode (Mode A vs. Mode B vs. Both)**: If not stated upfront, ask clearly whether the user wants:
   - **Mode A (Export Files Only)**: `research-result.md`, `responses.csv`, `responses.json`, and optional `.xlsx` / persona profile files (`.md`, `.txt`, `.docx`, `.pdf`).
   - **Mode B (Live Form Filling)**: Sequential `1..N` auto-fill and auto-submit on the Google Form via browser after final approval.
   - **Both (Mode A + Mode B)**: Export all datasets/profiles AND fill the live form sequentially.
6. **Email & Context-Specific Clarifications**: Ask any follow-up questions surfaced by the scanned form items:
   - If the form has a required **Email text input** (without mandatory Google OAuth login), ask whether the user wants to:
     - Supply `N` secondary Gmail addresses of their own, OR
     - Have the agent auto-generate synthetic, non-real Gmail addresses from each persona's name (for example: `Nguyen Le Huy Tam` -> `nguyenlehuytam{suffix}@gmail.com`, where `{suffix}` is birth year, birth date/month, or a random number).
   - If the form enforces **Google Account Sign-in**, inform the user that `N` secondary Gmail accounts will be needed (and never harvest or reuse third-party emails from the web).
7. Confirm missing parameters before proceeding; retain choices and submission authorization already given in this conversation. Routine recovery within the same approved URL, count and panel does not require asking again.

### Phase 2: Real-World Grounding (`search_web` + `social-pulse-researcher`)

1. Derive 3 to 5 focused research angles from the survey title and questions (user pain points, pricing sensitivity, trust/safety concerns, competitor switching reasons, local habits).
2. Read [social-pulse-researcher.md](./references/social-pulse-researcher.md) and [research-playbook.md](./references/research-playbook.md) before querying platforms.
3. **Tier 1 - Fixed Global Baseline (Always Run First, Passing Matched Locale Flags)**:
   Run `fetch_social_pulse.py` and `search_web` across the three low-friction global sources first (`web`/`google`, `reddit`, and `youtube`) using the `--lang` and `--country` matched to the user's prompt or survey locale:
   ```bash
   python scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang <LANG> --country <COUNTRY> --platforms reddit,youtube,news --out-json outputs/<run-name>/evidence-brief.json --out-md outputs/<run-name>/research-result.md
   ```
4. **Tier 2 - Locale-Aware Social Expansion**: Infer the target language and country from the **user's prompt language** and the **survey text, currency, or place names**, then query the matching regional platforms and native-language sources via `search_web` (with `site:` filters) and the browser subagent (`facebook`, `threads`, `instagram`, `twitter`/`X`, and the regional hubs mapped in [social-pulse-researcher.md](./references/social-pulse-researcher.md)) so findings and answers are grounded in sources from that locale.
5. **Opt-In Cross-Platform Sweep (Explicit User Request Only - OFF by Default)**: Do **not** search across all other apps/platforms in the supported list by default. Run this broad sweep **if and only if** the user explicitly asks to search across multiple different platforms or social networks (or names extra apps to include). When explicitly requested, expand across the remaining supported platforms in [social-pulse-researcher.md](./references/social-pulse-researcher.md) and [research-playbook.md](./references/research-playbook.md) (including `--platforms reddit,youtube,news,hn` plus `search_web` `site:` queries or read-only browser fallback across global social apps, review aggregators, and additional regional platforms), while respecting rate-limit pacing, capped post budgets, and hard stops (`NEED_LOGIN`, `PLATFORM_BLOCKED`, `RATE_LIMITED`).
6. **Insufficient / No-Data Decision Gate**: If the executed searches return no usable real-world data or insufficient evidence to ground the survey, **do not silently fabricate personas or auto-fill the form**. Stop and ask the user to choose one of three options:
   - **Option A (Weighted Random %)**: Fill or generate answers using percentage weights across options specified by the user (or even distribution).
   - **Option B (Random Personas)**: Generate `N` diverse synthetic personas without web grounding and synthesize responses from them.
   - **Option C (Stop)**: Abort the run and return only the search summary gathered so far.
7. Enrich and finalize the two outputs:
   - `evidence-brief.json`: Structured user segments, observed sentiment ratios, recurring themes, and source URLs.
   - `research-result.md`: Human-readable synthesis of findings, regional insights, cited links, and a **Recommended Follow-up Interview Questions** section built from the strongest objections of critical users.

### Phase 3: Personality Inference & Grounded Persona Panel (`N` Personas)

1. Read [persona-schema.md](./references/persona-schema.md) and [persona-panel.template.json](./templates/persona-panel.template.json).
2. Compute exact integer temperament and segment quotas from `outputs/<run-name>/evidence-brief.json` rather than guessing percentages:
   ```bash
   python scripts/plan_panel_quotas.py --evidence outputs/<run-name>/evidence-brief.json --count N --output outputs/<run-name>/panel-quotas.json
   ```
3. Derive segment proportions, `age_band` distribution, and `temperament` mix (`demanding` vs. `agreeable` vs. `neutral_pragmatic`) following `panel-quotas.json` and `evidence-brief.json`.
4. Generate `N` distinct persona records in `outputs/<run-name>/persona-panel.json` (or `.jsonl`), each containing:
   - Demographics: `id`, `display_name`, `secondary_display_name` (optional), `email` (optional), `age`, `age_band`, `age_group`, `gender`, `nationality`, `region`, `education`, `occupation`, `income_bracket`.
   - Grounded psychographics: `temperament`, `decision_driver`, `response_style`, `prior_experience`, `domain_context`, `behavioral_traits`, `answering_guidance`, `grounding_refs`, and `evidence_snippets`.
5. Validate the generated panel before synthesizing answers:
   ```bash
   python scripts/validate_panel.py --panel outputs/<run-name>/persona-panel.json --expected-count N
   ```

### Phase 4: Consistent, Non-Repetitive Response Synthesis

Synthesize answers persona-by-persona against `survey-schema.json` using these calibration rules:

1. **Multi-Anchor Rationale-First Scale Calibration**: For every Likert or numeric rating item, write a 1-sentence internal rationale from the persona's `behavioral_traits` and `domain_context` first, then match it to a multi-anchor calibration rubric (4 to 6 distinct nuance anchors per scale level, such as hesitant conditional agreement vs. emphatic endorsement) to prevent level-4 clustering.
2. **Anti-Neutrality & Polarity Awareness**: Minimize neutral middle picks (e.g., `3` on a 1-5 scale). When uncertain, check statement polarity (`positive` statements lean `4-5`; `negative` statements lean `1-2`) while staying faithful to the persona's `temperament`.
3. **Cross-Section Differentiation**: Vary scores across survey sections/constructs according to `answering_guidance` (for example, satisfied with convenience but critical of pricing or governance). Never assign flat uniform ratings.
4. **Adjacent-Respondent Variance (`X` vs `X-1`)**: When choosing between adjacent pairs (`4`/`5` or `1`/`2`), respondent `X` must not copy respondent `X-1`'s exact pattern on the same question sequence. Alternate naturally to preserve realistic variance.
5. **Natural Open-Text**: Match the persona's tone and realistic brevity (3-10 word casual notes or 1-2 plain sentences; never polished multi-bullet AI essays).
6. **Cross-Question Logic**: Ensure dependent answers stay consistent (a persona who reports never using a service cannot later report high weekly spending on it).

### Phase 5: Output, Excel Workbook & Optional Live Form Submission

#### Mode A: Dataset & Report Export (Default)
Run the exporter script to produce structured deliverables inside `outputs/<run-name>/`:
```bash
python scripts/export_results.py \
  --schema outputs/<run-name>/survey-schema.json \
  --panel outputs/<run-name>/persona-panel.json \
  --responses outputs/<run-name>/responses.json \
  --evidence outputs/<run-name>/evidence-brief.json \
  --out-dir outputs/<run-name> \
  --xlsx \
  --persona-md \
  --persona-txt
```
- Omit `--xlsx` if the user does not need an Excel workbook.
- Use `--persona-md` (`personas-profile.md`) and `--persona-txt` (`personas-profile.txt`) to export readable persona personality profiles with grounding references; add `--persona-docx` (requires `python-docx`) or `--persona-pdf` (requires `reportlab`) when requested.
- When exporting after a Mode B `fill_google_form.py` run, pass `--submission-log outputs/<run-name>/browser-run/submission-log.json` to merge confirmed `submission_status` and `submitted_at` values automatically without modifying input files.
- For A/B concept or pricing tests on the same persona panel, pass `--compare responses-b.json --label-a "Concept A" --label-b "Concept B"` to generate `comparison-report.md` and an `AB_Comparison` sheet inside `survey-output.xlsx`.
- When `--xlsx` is enabled, `survey-output.xlsx` includes 4 sheets: `Research_Findings`, `Personas`, `Survey_Responses`, and `Summary_Stats` (plus `AB_Comparison` when `--compare` is used).

#### Mode B: Sequential Live Form Filling & Auto-Submit
1. Read [ethics-and-limits.md](./references/ethics-and-limits.md) and [browser-form-filling.md](./references/browser-form-filling.md) before live form filling. The latter covers browser startup recovery, optional Playwright execution, Unicode labels and durable submission tracking.
2. **User-Aligned Execution**: Because personas and responses are grounded in real researched data (or an explicitly confirmed fallback), execute the user's requested form-filling workflow directly once all parameters are confirmed. Do not refuse or substitute a dry-run unless a technical hard stop occurs.
3. **Sequential 1-by-1 Tab Lifecycle (`1..N`)**: Once the user confirms `N`, target URL, and persona settings, launch the browser subagent and process **strictly one persona at a time**:
   - **Persona 1**: Open a fresh browser tab to the survey URL -> fill every question across all pages for Persona 1 -> click **Submit ("Gui" / "Submit")** automatically (unless the user explicitly asked to pause before Submit) -> verify submission confirmation -> **close the tab**.
   - **Persona 2**: Open a new fresh tab to the same survey URL -> fill for Persona 2 -> click **Submit** -> verify confirmation -> **close the tab**.
   - **Persona `3..N`**: Repeat the exact `open tab -> fill -> click Submit -> close tab` loop sequentially until all `N` personas are submitted.
4. **Incognito / Clean Session Isolation**: If the Google Form records per-Gmail or browser-session submission history, run each submission in an **incognito / isolated clean browser session** so prior answers or cached form state are never carried over.
5. **Strict Email & Gmail Rules**:
   - **Never Use Third-Party Emails**: Never scrape, look up, or reuse real Gmail/email addresses belonging to other users on the internet.
   - **Plain Required Email Field**: Use either the `N` secondary emails provided by the user, or (when confirmed by the user) auto-generated non-real Gmail strings derived from each persona's ASCII-normalized name plus a suffix such as birth year, date/month, or random digits (e.g., `nguyenlehuytam1999@gmail.com`).
   - **Mandatory Google Account Login**: If the form forces Google OAuth Sign-in ("1 response per person"), ask the user to provide/use `N` secondary Gmail accounts and pause on the active tab when login is required so the user can sign in themselves. Never ask for passwords.
6. **Hard Stop Rules**: Immediately stop on the active tab and notify the user if any CAPTCHA or anti-bot verification challenge appears. Never attempt to bypass anti-bot gates.
7. **Reusable Browser Helper**: For public Google Forms with supported question types, use `scripts/fill_google_form.py` when a connected browser cannot complete the task and local Playwright is available. Pass `--submit` once live submission is authorized; omit it only for a requested pre-submit preview or a local test. Reuse the same `--run-dir` for the whole panel and every resume. By default `--record-video true` saves session videos into `outputs/videos/<run-name>/` with an auto-updated `outputs/videos/README.md` cleanup log; pass `--record-video false` (recommended on large batches `N >= 25`) to capture screenshots only into `outputs/screenshots/<run-name>/` with `outputs/screenshots/README.md`. The helper leaves inputs unchanged and records statuses in `submission-log.json`; use that ledger when exporting final statuses.
8. **No Blind Retry After Submit**: Save `submitting` before clicking. Require explicit confirmation, preserve text/screenshots, then mark `submitted`. Skip confirmed personas on resume. If a click may have reached the server but confirmation is unavailable, mark `uncertain` and reconcile evidence before any retry. Do not regenerate the panel, erase its ledger, or open a new run directory to resend it.

### Phase 6: Verification, Wording Audit & Traceability

1. Run validation on the final response set:
   ```bash
   python scripts/validate_panel.py --panel outputs/<run-name>/persona-panel.json --responses outputs/<run-name>/responses.json --schema outputs/<run-name>/survey-schema.json
   ```
2. **Questionnaire Wording Audit**: Inspect items where opposing `temperament` groups (`demanding` vs. `agreeable`) converge abnormally on the exact same score; flag those items in the final summary as potentially leading or ambiguous.
3. Verify all source URLs in `research-result.md` and present a clear **Synthetic Data Disclosure** note reminding the user of appropriate research/testing boundaries.
