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
  version: "1.0.0"
---

# Persona Panel Builder

Create realistic, evidence-backed respondent panels and survey datasets grounded in real online user discussions rather than generic LLM guesses.

## Inputs to Confirm

Gather or infer these inputs from the user request:
- **Survey source**: A public Google Form URL, another survey URL, or a pasted list of questions/sections.
- **Sample size (`N`)**: Number of respondent personas to generate (default: `10` if unspecified).
- **Target market / language**: Region, demographic focus, or language (inferred from survey text, currency, or place names if omitted).
- **Delivery mode**:
  - **Dataset Export (default)**: `research-result.md`, `responses.csv`, `responses.json`, and optional `survey-output.xlsx` (Excel workbook).
  - **Live Form Filling (only when explicitly requested)**: Fill a web form via the browser subagent under strict safety rules.

---

## 6-Phase Workflow

### Phase 1: Survey Ingestion & Schema Extraction

1. If the user provides a public Google Form URL, extract the structure using:
   ```bash
   python scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json
   ```
2. If `parse_google_form.py` reports a private, multi-page, or JS-only form (or if the survey is on another platform such as Typeform or Microsoft Forms), inspect the form read-only with the browser subagent and map it to [survey-schema.template.json](./templates/survey-schema.template.json).
3. If the user pastes questions directly in chat, normalize them into `survey-schema.json` with `question_id`, `section`, `text`, `type`, `required`, `polarity`, and `options`.

### Phase 2: Real-World Grounding (`search_web` + `social-pulse-researcher`)

1. Derive 3 to 5 focused research angles from the survey title and questions (user pain points, pricing sensitivity, trust/safety concerns, competitor switching reasons, local habits).
2. Read [social-pulse-researcher.md](./references/social-pulse-researcher.md) and [research-playbook.md](./references/research-playbook.md) before querying platforms.
3. **Tier 1 - Fixed Global Baseline (Always Run First, No Language Inference Needed)**:
   Run `fetch_social_pulse.py` and `search_web` across the three low-friction global sources first (`web`/`google`, `reddit`, and `youtube`) to gather baseline reviews, discussions, and statistics:
   ```bash
   python scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --platforms reddit,youtube,news --out-json evidence-brief.json --out-md research-result.md
   ```
4. **Tier 2 - Locale-Aware Social Expansion**: Infer the target language and country from the survey text, currency, or place names, then expand to social and regional platforms via `search_web` (with `site:` filters) and the browser subagent (`facebook`, `threads`, `instagram`, `twitter`/`X`, or regional forums such as VOZ/TinhTe for Vietnam, Xiaohongshu/Bilibili/Zhihu for China, Naver/Kakao for South Korea) whenever Tier 1 needs deeper local context or lacks sufficient responses.
5. **Insufficient / No-Data Decision Gate**: If both Tier 1 and Tier 2 searches return no usable real-world data or insufficient evidence to ground the survey, **do not silently fabricate personas or auto-fill the form**. Stop and ask the user to choose one of three options:
   - **Option A (Weighted Random %)**: Fill or generate answers using percentage weights across options specified by the user (or even distribution).
   - **Option B (Random Personas)**: Generate `N` diverse synthetic personas without web grounding and synthesize responses from them.
   - **Option C (Stop)**: Abort the run and return only the search summary gathered so far.
7. Enrich and finalize the two outputs:
   - `evidence-brief.json`: Structured user segments, observed sentiment ratios, recurring themes, and source URLs.
   - `research-result.md`: Human-readable synthesis of findings, regional insights, cited links, and a **Recommended Follow-up Interview Questions** section built from the strongest objections of critical users.

### Phase 3: Personality Inference & Grounded Persona Panel (`N` Personas)

1. Read [persona-schema.md](./references/persona-schema.md) and [persona-panel.template.json](./templates/persona-panel.template.json).
2. Derive segment proportions, `age_band` distribution, and `temperament` mix (`demanding` vs. `agreeable` vs. `neutral_pragmatic`) directly from `evidence-brief.json` rather than using uniform random sampling.
3. Generate `N` distinct persona records in `persona-panel.json` (or `.jsonl`), each containing:
   - Demographics: `id`, `display_name`, `secondary_display_name` (optional), `age`, `age_band`, `age_group`, `gender`, `nationality`, `region`, `education`, `occupation`, `income_bracket`.
   - Grounded psychographics: `temperament`, `domain_context`, `behavioral_traits`, `answering_guidance`, and `grounding_refs`.
4. Validate the generated panel before synthesizing answers:
   ```bash
   python scripts/validate_panel.py --panel persona-panel.json --expected-count N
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
Run the exporter script to produce structured deliverables:
```bash
python scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```
- Omit `--xlsx` if the user does not need an Excel workbook.
- When `--xlsx` is enabled, `survey-output.xlsx` includes 4 sheets: `Research_Findings`, `Personas`, `Survey_Responses`, and `Summary_Stats` (discrete counts, averages, and **Soft Confidence / Expected Scale Distribution** for small-`N` smoothing).

#### Mode B: Live Form Filling (Explicit User Request Only)
1. Read [ethics-and-limits.md](./references/ethics-and-limits.md) before touching any live form.
2. **Fulfill Requested Form Filling**: When the user explicitly asks to fill out the form/survey after research grounding (or after selecting a Phase 2 fallback option), **do not refuse or substitute a dry-run**. Execute the form-filling workflow unless a technical hard stop occurs.
3. Confirm exact submission count `N`, target URL, and whether to stop before the final Submit button for manual user review.
4. Delegate form entry to the browser subagent, using one clean tab/session per persona.
5. **Hard Stop Rules**: Immediately stop and hand over to the user if any CAPTCHA, anti-bot verification, or mandatory login wall ("1 response per person") appears. Never attempt to bypass gates.

### Phase 6: Verification, Wording Audit & Traceability

1. Run validation on the final response set:
   ```bash
   python scripts/validate_panel.py --panel persona-panel.json --responses responses.json --schema survey-schema.json
   ```
2. **Questionnaire Wording Audit**: Inspect items where opposing `temperament` groups (`demanding` vs. `agreeable`) converge abnormally on the exact same score; flag those items in the final summary as potentially leading or ambiguous.
3. Verify all source URLs in `research-result.md` and present a clear **Synthetic Data Disclosure** note reminding the user of appropriate research/testing boundaries.
