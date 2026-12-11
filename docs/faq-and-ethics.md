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
- On other agents, use a connected browser MCP, or the optional `fill_google_form.py` helper with Playwright and installed Chrome/Edge. See [browser-form-filling.md](../skills/persona-panel-builder/references/browser-form-filling.md).

### Browser initialization fails with Windows error `1920`
- Reset the host browser runtime once and retry. If it still fails before opening a page, use the optional Playwright helper where execution permissions allow it. This restores the task workflow; it does not repair the host bridge or require changes to Windows security settings.

### Dropdown, Vietnamese Submit label, or confirmation wait fails
- Use visible dropdown clones and wait for the bound input value; wait for checkbox/radio state updates rather than reading immediately. Normalize Vietnamese text with NFC, and guard `document.body` while navigation is in progress. These behaviors are implemented in the helper and covered by local browser fixtures.

### A timeout occurred after Submit. Can I run it again?
- Keep the same run directory. Inspect the saved text, screenshot and URL for that exact attempt. A recorded-response confirmation can reconcile it as `submitted`; otherwise keep `uncertain` and stop. The helper never automatically resends uncertain submissions and skips confirmed ones on resume. HTTP 200 or a `formResponse` URL alone is insufficient proof.

### What happens if no real-world data is found online?
- By design, the skill stops at the **No-Data Decision Gate** and asks whether you want to:
  1. Fill using percentage weights (`%`),
  2. Generate `N` un-grounded random personas, or
  3. Stop the run.

### How does Mode B submit `N` responses without mixing tabs or browser history?
- Mode B runs **strictly 1 persona at a time**: for Persona 1 it opens a fresh tab to the survey URL, fills every question, clicks **Submit**, waits for confirmation, and **closes the tab** before opening a new tab for Persona 2 (repeating through Persona `N`).
- If the Google Form tracks per-Gmail or session history, the browser subagent uses an **incognito / isolated clean session** so earlier responses are not retained.

### What if my Google Form requires an email address or Gmail account?
- **Never Third-Party Emails**: The agent never scrapes or reuses real people's email addresses from the internet.
- **Required Email Text Field (No Google OAuth)**: The agent asks whether you want to supply `N` secondary emails of your own, OR auto-generate synthetic non-real Gmail addresses from each persona's name (for example: `Nguyen Le Huy Tam` -> `nguyenlehuytam1999@gmail.com` using birth year, date/month, or random digits).
- **Mandatory Google Account Login ("1 response per person")**: The agent asks you for `N` secondary Gmail accounts and pauses at the sign-in prompt so you can log in manually (it never asks for passwords).

---

## 2. Synthetic Data Disclosure & Ethical Boundaries

- **Intended Use**: Questionnaire pre-testing, wording bias detection, UX prototyping, and exploratory consumer research.
- **Disclosure**: Always label exported files (`research-result.md`, `responses.csv`, `responses.json`, `survey-output.xlsx`) as **Synthetic / AI-Simulated Respondents Grounded in Public Web Research**.
- **Prohibited Misrepresentation**: Do not submit synthetic responses as human-collected data in formal academic theses, peer-reviewed studies, clinical trials, or IRB-regulated submissions.
- **Live Form Filling**: Runs sequentially (`1..N`, auto-submitting and closing each tab before opening the next) once confirmed by the user, uses incognito isolation when history is tracked, never uses third-party real emails, and stops immediately if a CAPTCHA or anti-bot gate appears.
