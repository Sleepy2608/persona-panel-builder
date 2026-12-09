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

Live submission via the browser subagent is **disabled by default** and runs only when explicitly requested by the user:
1. **Fulfill Valid Requests**: When the user explicitly asks to fill a public survey/form after gathering evidence (or confirming a no-data fallback option), proceed with the browser subagent rather than refusing the task.
2. **Explicit Confirmation**: Confirm target URL, respondent count `N`, and whether the browser should pause before the final Submit button for manual review.
3. **CAPTCHA & Anti-Bot Hard Stop**: If any CAPTCHA, Turnstile, "Verify you are human", or rate-limit challenge appears, **stop immediately** and notify the user. Never attempt to solve, wait out, or bypass anti-bot gates.
4. **Login Wall Hard Stop**: If a form requires Google Sign-in or restricts submissions to "1 response per person", **stop immediately** and do not attempt multi-account or session workarounds.
5. **Pacing**: Space live submissions responsibly; never flood a third-party endpoint.
