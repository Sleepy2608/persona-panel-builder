# User Guide

This guide walks through typical ways to use `persona-panel-builder` with your AI coding agent.

## 1. Quick Start Prompts

### Scenario A: Analyze a Google Form and Export CSV + Excel
> "Use `persona-panel-builder` on `<GOOGLE_FORM_URL>`. Research real user reviews in Vietnam, build `N = 20` grounded personas, synthesize consistent answers, and export `survey-output.xlsx`."

### Scenario B: Paste Questions Directly (No Live Form)
> "Use `persona-panel-builder` for these 8 SaaS pricing survey questions. Target US remote workers, `N = 15`, and export `research-result.md` + `responses.csv`."

### Scenario C: Grounded Research + Live Form Filling
> "Use `persona-panel-builder` on `<GOOGLE_FORM_URL>`. First gather real reviews and show me `research-result.md`, then fill the form for `10` personas and pause before Submit."

---

## 2. What Happens in Each Step

1. **Survey Extraction**: Public Google Forms are parsed automatically into `survey-schema.json`. Multi-page or JS-only forms are inspected read-only via the browser subagent.
2. **Real-World Grounding**:
   - Tier 1 checks `web`/`google`, `reddit`, and `youtube`.
   - Tier 2 infers language/country from your survey text and expands to `facebook`, `threads`, `instagram`, `twitter`/`X`, or regional forums.
   - Outputs `evidence-brief.json` and human-readable `research-result.md` (with **Recommended Follow-up Interview Questions**).
3. **No-Data Decision Gate**: If online searches return insufficient real-world evidence, the agent stops and asks you to choose:
   - **Option A**: Fill using your specified percentage weights.
   - **Option B**: Generate `N` random synthetic personas without web grounding.
   - **Option C**: Stop and return only the search summary.
4. **Persona Panel & Validation**: Generates `N` distinct personas (`temperament`, `domain_context`, `behavioral_traits`, `answering_guidance`) and validates diversity with `validate_panel.py`.
5. **Export or Live Form Entry**:
   - **Mode A (Default)**: Generates `responses.csv`, `responses.json`, and optional `survey-output.xlsx` (4 sheets: `Research_Findings`, `Personas`, `Survey_Responses`, `Summary_Stats`).
   - **Mode B (Explicit Request)**: Fills the web form via the browser subagent (built into Antigravity; requires a browser MCP server on other agents). Uses a clean tab per persona, can pause right before Submit for manual review, and stops immediately on the active tab if a CAPTCHA or mandatory login wall appears so you can handle it yourself without losing progress.
