# Ethics, Disclosure & Technical Limits

## 1. Appropriate Use & Synthetic Data Disclosure

`persona-panel-builder` generates **synthetic, evidence-grounded respondent panels**. It is designed for:
- Pre-testing survey clarity, wording bias, and flow before launching to human participants.
- Rapid concept validation, pricing sensitivity exploration, and UX prototyping.
- Demonstrating sample pipelines or augmenting exploratory research when clearly labeled.

**Mandatory Disclosure Rule**:
- Always label exported datasets (`research-result.md`, CSV/JSON/Excel outputs) as **Synthetic / AI-Simulated Respondents Grounded in Public Web Research**.
- Never misrepresent synthetic responses as human-collected data in formal academic theses, peer-reviewed publications, clinical studies, or regulated filings where human IRB/consent data is required.

---

## 2. Live Form Filling Safeguards (Mode B)

Live submission via the browser subagent runs once the user explicitly requests live form filling and confirms all survey parameters:
1. **User-Aligned Grounded Execution**: Because panel responses are grounded in real researched data (or a user-selected fallback), fulfill the user's confirmed form-filling request directly rather than refusing or substituting a dry-run.
2. **Sequential 1-by-1 Tab Lifecycle & Auto-Submit**: After user confirmation, process strictly one respondent at a time (`1..N`): open a fresh tab to the survey URL, fill Persona `i`'s answers, click **Submit ("Gui" / "Submit")** automatically (unless the user requested a pre-submit pause), confirm submission, and **close the tab** before opening a new tab for Persona `i + 1`.
3. **Incognito / Session Isolation**: When a Google Form saves per-Gmail or browser-session history, use an incognito or isolated clean browser context so previous submission history is not retained across personas.
4. **Strict Email & Gmail Rules**:
   - **Never Use Third-Party Emails**: Strictly prohibited from harvesting, guessing, or reusing real Gmail/email addresses belonging to other people online.
   - **Email Text Field (No OAuth Required)**: Ask the user whether to use `N` secondary emails they provide, or auto-generate non-real synthetic Gmail strings from each persona's name (e.g., `nguyenlehuytam{suffix}@gmail.com` where `{suffix}` is birth year, date/month, or a random number).
   - **Mandatory Google OAuth Sign-In**: If the form enforces Google Account login ("1 response per person"), ask the user for `N` authorized secondary accounts and pause on the login screen for the user to sign in manually. Never ask for passwords or attempt session-bypass workarounds.
5. **CAPTCHA & Anti-Bot Hard Stop**: If any CAPTCHA, Turnstile, "Verify you are human", or rate-limit challenge appears, **stop immediately** on the active tab and notify the user. Never attempt to solve, wait out, or bypass anti-bot gates.
6. **Pacing**: Space sequential submissions responsibly; never flood an endpoint with parallel tabs.
7. **Durable Confirmation & Resume**: Keep a submission log for the same URL and panel. Persist `submitting` before the click; mark `submitted` only after explicit recorded-response confirmation. Preserve screenshots/text and skip confirmed personas. Keep any unconfirmed post-click attempt `uncertain` until its evidence is reconciled; never resend it blindly or discard its log. The optional helper and [browser recovery guide](./browser-form-filling.md) implement this flow without changing host security settings or bypassing access restrictions.
