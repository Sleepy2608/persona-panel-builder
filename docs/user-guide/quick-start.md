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

1. **Full Survey Scan First**: All sections and questions of the Google Form are extracted into `survey-schema.json` before any web search or persona generation starts (checking for required Email fields or login rules upfront).
2. **Interactive Brainstorm (`/grill-me` Style)**: If you have not specified sample size `N`, dominant temperament (positive, critical, neutral, or full spectrum), or target customer demographics (age, occupation, gender, location), the agent interviews you concisely to lock in those parameters before researching.
3. **Real-World Grounding**:
   - Tier 1 checks `web`/`google`, `reddit`, and `youtube`.
   - Tier 2 infers language/country from your survey text and expands to `facebook`, `threads`, `instagram`, `twitter`/`X`, or regional forums.
   - Outputs `evidence-brief.json` and human-readable `research-result.md` (with **Recommended Follow-up Interview Questions**).
4. **No-Data Decision Gate**: If online searches return insufficient real-world evidence, the agent stops and asks you to choose:
   - **Option A**: Fill using your specified percentage weights.
   - **Option B**: Generate `N` random synthetic personas without web grounding.
   - **Option C**: Stop and return only the search summary.
5. **Persona Panel & Validation**: Generates `N` distinct personas (`temperament`, `domain_context`, `behavioral_traits`, `answering_guidance`, `grounding_refs`, `evidence_snippets`) and validates diversity with `validate_panel.py`.
6. **Export or Sequential Live Form Submission**:
   - **Mode A (Default when live filling is not requested)**: Generates `responses.csv`, `responses.json`, optional `survey-output.xlsx`, persona profiles (`personas-profile.md`/`.txt`/`.docx`/`.pdf`), and A/B comparison reports (`comparison-report.md`).
   - **Mode B (Confirmed Live Form Filling)**: Once you confirm all settings, the browser subagent (built into Antigravity; requires a browser MCP server on other agents) processes **1 persona at a time** (`1..N`): opens a fresh tab (using incognito/clean session isolation when the form tracks Gmail/session history), fills all answers for Persona `i`, clicks **Submit ("Gui" / "Submit")** automatically, closes that tab, and opens a fresh tab for Persona `i + 1`. Stops immediately on the active tab if a CAPTCHA or mandatory login wall appears so you can handle it yourself without losing progress.
