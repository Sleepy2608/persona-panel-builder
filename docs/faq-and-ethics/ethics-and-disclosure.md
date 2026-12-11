# Synthetic Data Disclosure & Ethical Boundaries

- **Intended Use**: Questionnaire pre-testing, wording bias detection, UX prototyping, and exploratory consumer research.
- **Disclosure**: Always label exported files (`research-result.md`, `responses.csv`, `responses.json`, `survey-output.xlsx`, `personas-profile.*`) as **Synthetic / AI-Simulated Respondents Grounded in Public Web Research**.
- **Prohibited Misrepresentation**: Do not submit synthetic responses as human-collected data in formal academic theses, peer-reviewed studies, clinical trials, or IRB-regulated submissions.
- **Privacy & PII Protection**: `fetch_social_pulse.py` automatically masks accidental email addresses (`[redacted-email]`) and 9+ digit phone numbers (`[redacted-phone]`) from scraped public posts. Never commit live survey outputs, local email lists, or `.env` files to Git.
- **Live Form Filling**: Runs sequentially (`1..N`, auto-submitting and closing each tab before opening the next) once confirmed by the user, uses incognito isolation when history is tracked, never uses third-party real emails, and stops immediately if a CAPTCHA or anti-bot gate appears.
