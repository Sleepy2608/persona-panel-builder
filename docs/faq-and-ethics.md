# FAQ, Troubleshooting & Ethics

## 1. Common Issues & Solutions

### `parse_google_form.py` fails with "Could not locate FB_PUBLIC_LOAD_DATA_"
- **Cause**: The Google Form requires Google Sign-in, restricts access to an organization, or uses a non-standard wrapper.
- **Fix**: Inspect the form read-only via the browser subagent, or paste the questions directly in chat for Phase 1 normalization.

### `export_results.py --xlsx` skips `.xlsx` generation
- **Cause**: `openpyxl` is not installed in your active Python environment (`responses.csv` and `responses.json` are still created).
- **Fix**: Install `openpyxl` with `pip install openpyxl` and re-run with `--xlsx`.

### `fetch_social_pulse.py` returns `blocked` or `rate_limited` on a site
- **Cause**: The target platform returned HTTP 401/403/429 or requires JavaScript rendering.
- **Fix**: Keep the results already gathered from other Tier 1/Tier 2 sources and use `search_web` (`site:...`) or the browser subagent for public threads. Never attempt to bypass CAPTCHAs or login walls.

### Do I need to open Chrome DevTools manually for Mode B?
- **No**. On Antigravity, the built-in Browser Subagent drives Chrome behind the scenes to read the form DOM, fill fields, and advance pages. You only need to use a public `/viewform` URL (never an owner `/edit` URL).
- If you run this skill on another coding agent without a built-in browser subagent, attach a browser MCP (such as Chrome DevTools MCP or Playwright MCP) to enable Mode B.

### What happens if no real-world data is found online?
- By design, the skill stops at the **No-Data Decision Gate** and asks whether you want to:
  1. Fill using percentage weights (`%`),
  2. Generate `N` un-grounded random personas, or
  3. Stop the run.

---

## 2. Synthetic Data Disclosure & Ethical Boundaries

- **Intended Use**: Questionnaire pre-testing, wording bias detection, UX prototyping, and exploratory consumer research.
- **Disclosure**: Always label exported files (`research-result.md`, `responses.csv`, `responses.json`, `survey-output.xlsx`) as **Synthetic / AI-Simulated Respondents Grounded in Public Web Research**.
- **Prohibited Misrepresentation**: Do not submit synthetic responses as human-collected data in formal academic theses, peer-reviewed studies, clinical trials, or IRB-regulated submissions.
- **Live Form Filling**: Only runs when explicitly requested by the user and stops immediately if a CAPTCHA, anti-bot gate, or mandatory login wall appears.
