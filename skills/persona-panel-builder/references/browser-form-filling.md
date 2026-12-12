# Reliable Google Form Filling

Read for Mode B. Keep the approved URL, count, persona answers and submission log together. Browser layout, access rules and Google Forms internals can change; stop on an unrecognized question or uncertain submission rather than guessing.

## Find the form before asking for a link

If the user identifies the project as the source, inspect README and docs and search for `docs.google.com/forms`, `forms.gle` or `viewform`. Exclude `.git`, dependency directories and old generated runs. Use a documented demo when that is the requested target; ignore `EXAMPLE` and `<FORM_URL>` placeholders. If multiple real forms remain plausible, ask which one.

## Recover browser startup

Prefer the host's connected browser tools. If their runtime cannot start, reset it once and retry initialization. A Windows `CreateProcessWithLogonW failed: 1920` error occurs before loading the form; repeated navigation attempts cannot fix it.

Where host tools and execution permissions permit, use the helper below with installed Chrome or Edge in a fresh automation context. Keep the distinction clear: this restores the form workflow, not the broken host browser bridge. Do not change OS security settings or reuse the user's normal browser profile. If local processes are also unavailable, save the prepared dataset and report the environment error.

The optional dependency is Playwright:

```bash
python -m pip install playwright
```

`--channel chrome` uses installed Chrome; `--channel msedge` uses installed Edge. For an existing Playwright Chromium installation, select `--channel chromium`. Install its browser only when needed and allowed by the host. Mode A does not need Playwright. To avoid Windows console encoding failures, use `python -X utf8` when inspecting Unicode form data; the new helper also sets its console output to UTF-8.

## Run the approved panel

From the skill folder (or prefix `scripts/` with its repository path):

```bash
python -X utf8 scripts/fill_google_form.py \
  --schema outputs/<run-name>/survey-schema.json --panel outputs/<run-name>/persona-panel.json \
  --responses outputs/<run-name>/responses.json --run-dir outputs/<run-name>/browser-run \
  --channel chrome --record-video true --submit
```

Add `--headless` when a visible browser is unnecessary. `--limit 1` sends only the next unconfirmed persona; repeat with the same run directory to continue. Without `--submit`, the helper fills and checks the pages, saves a preview, and closes the context without sending. Do not replace an authorized live run with a preview as an extra approval step.

### Video recording vs. screenshots (`--record-video true|false`)

- **`--record-video true` (default):** Records each persona's browser session as `.webm` under `outputs/videos/<run-name>/` and updates `outputs/videos/README.md` with timestamps, form URL, statuses, file names, file sizes, and a safe-cleanup note. Normal per-persona screenshots are skipped; if an error or hard stop occurs, a `-stopped.png` diagnostic screenshot is still saved under `outputs/screenshots/<run-name>/`.
- **`--record-video false`:** Disables video recording and captures PNG screenshots only (`-before-submit.png`, `-confirmation.png`, `-stopped.png`) under `outputs/screenshots/<run-name>/`, updating `outputs/screenshots/README.md`. Recommended for large batches (`N >= 25`) to keep disk usage low.
- Override media roots with `--video-dir` or `--screenshot-dir` when needed. Deleting old folders inside `outputs/videos/` or `outputs/screenshots/` frees disk space safely without affecting `responses.csv`, `survey-output.xlsx`, or `submission-log.json`.
- Note: `--record-video` controls the Playwright helper (`fill_google_form.py`); built-in host browser subagent recordings (such as Antigravity's internal playback log) are managed by the host application itself.

Supported types: radio, checkbox, dropdown, scale, single-choice grid, short text and paragraph. Date/time, uploads, checkbox grids, custom validation, branching and additional email/account collection may need the connected browser. The helper checks visible question counts and stops on a schema mismatch; do not assume extraction proves a form has no login or additional fields.

## DOM details that caused real failures

- Scope questions to a unique question card using its heading, then locate controls within it. For grids, scope each choice to its row's radiogroup.
- Google Forms section titles are also listitems with headings. Count question cards using their level-3 headings; level-2 section headings are not extra questions.
- Preserve Unicode literally in CSS attribute values. JSON `\uXXXX` escapes are not equivalent CSS escapes; use `json.dumps(value, ensure_ascii=False)` for option attribute strings.
- An open dropdown may render a visible clone outside the question card. Select the single visible page-level option, then wait for `aria-expanded=false` and the underlying `input[name=entry.N]` to contain the choice. A hidden option's `aria-selected` flag can remain stale during animation.
- Radio/checkbox changes and menu closing are asynchronous. Use Playwright assertions that wait for checked/value attributes; immediate reads can report a false failure. Do not force-click hidden controls or set hidden input values directly.
- Normalize button text and confirmation text with Unicode NFC. Vietnamese `Gửi` may be rendered with a separate combining mark. Do not rely on an ASCII `Gui` label or a regex that recognizes only one Unicode representation.
- A navigation can temporarily remove `document.body`. Guard it in the confirmation predicate and wait for explicit recorded-response text. A button click, HTTP 200, or `/formResponse` URL by itself is not proof of recording.

## Submission log and recovery

The helper writes `submission-log.json` atomically and fingerprints the source URL, schema, persona IDs and answers. It does not rewrite input JSON. Keep this directory when resuming, and merge its confirmed statuses into export copies when needed. Do not regenerate answers underneath a live run.

States: `filling`, `failed_before_submit`, `filled_not_submitted`, `submitting`, `submitted`, `uncertain`, `blocked`. Confirmed personas are skipped. A normal pre-submit layout failure may be retried after correction; a login/CAPTCHA/access gate is not automatically retried. A `run.lock` prevents concurrent execution; check that no process is active before removing a stale lock.

After a post-click error, inspect the saved page text, screenshot and URL. If they explicitly show the same attempt's recorded-response confirmation, reconcile that attempt as `submitted`, recording the evidence and reason. If evidence is insufficient, keep `uncertain` and stop; never click Submit again just because a wait timed out. The helper attempts this reconciliation on the current page without a second click and refuses to resume while any uncertain attempt remains.

Do not swap to a new run directory to evade a fingerprint mismatch, an uncertain result or an account's response limit. An isolated context prevents stale answers; it does not grant permission to bypass access restrictions. CAPTCHA, mandatory login and HTTP 401/403/429 stop execution. The CLI saves available evidence and closes its owned browser; use the host browser's manual takeover workflow when user login is required.

For sandbox submissions, put a short synthetic-data disclosure in an appropriate free-text field. Report confirmed totals from the ledger and preserve screenshots; do not describe synthetic scenarios as human respondents.
