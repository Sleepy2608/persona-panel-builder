# Intake Interview Guide (`/grill-me` Style)

Use these questions right after scanning the full survey in Phase 1 whenever the user has not already specified respondent count, sentiment balance, or audience details. Ask only what is still missing, in plain language that matches the user's language.

## Pre-Interview: Infer Survey Framing & Recommend Defaults

Before asking, inspect the scanned questions in `survey-schema.json` to infer what kind of survey it is, then lead each question with a concrete `(Recommended)` default so the user can approve quickly or adjust:

| Inferred Survey Type | Suggested Sentiment Mix (Pos / Neutral / Neg) | Suggested Sample Size (`N`) |
| :--- | :--- | :--- |
| **Service / Product Satisfaction (UX, travel, ESG, post-use)** | `65%` positive / `20%` neutral / `15%` critical | `10-15` (quick pilot) or `30` (3-4 segments) |
| **New Concept, Pricing, or Market Entry** | `35%` positive / `35%` neutral-pragmatic / `30%` skeptical | `30` (baseline) or `50` (A/B or multi-region) |
| **Pain-Point, Churn, or Complaint Audit** | `25%` positive / `25%` neutral / `50%` critical | `15-30` (focused issue discovery) |

## Core Questions

1. **How many respondents (`N`) should we generate or submit?**
   - Ask for an exact number (for example: `10`, `30`, or `50`).

2. **How should the reviews and attitudes be weighted?**
   - Mostly positive reviews (`agreeable` majority).
   - Mostly critical or negative reviews (`demanding` majority).
   - A mixed spread of positive, negative, and neutral opinions based on what people actually say online.
   - Custom percentages set by the user (for example: `60%` positive, `25%` negative, `15%` neutral).
   - **Sampling rule when percentages are set**: Start from the top comments on each thread and work downward until each bucket hits its target share. Record the exact source URL for every comment or post used (`grounding_refs` and `evidence_snippets`).

3. **Who is the main audience for this survey, and do you want specific demographic percentages?**
   - Ask about age ranges, occupations, gender split, and city or country.
   - If the user wants hard quotas (such as `70%` university students and `30%` office workers, or `60%` female and `40%` male), lock those numbers before research starts.

4. **How familiar should respondents be with the topic or product?**
   - Ask whether everyone is an active user, or if a share (for example `15%` to `25%`) should be occasional users or skeptics who tried it once and left.

5. **Are there specific sources, time windows, or local communities to prioritize?**
   - Ask whether to stick to recent posts (such as the last 6 to 12 months) and whether the user has specific subreddits, forums, or statistical links they want included first.

6. **How should open-ended answers sound?**
   - Ask whether text responses should be brief and casual (a few words to one sentence, like typical form takers) or more detailed, and confirm the response language.

7. **Delivery mode and email checks**
   - Ask which delivery mode the user wants if they did not state it upfront:
     - **Mode A (Export files only)**: `research-result.md`, `responses.csv`, `responses.json`, and optional `.xlsx`, `personas-profile.md`/`.txt`/`.docx`/`.pdf`, or A/B `--compare`.
     - **Mode B (Live form filling)**: Fill and submit the Google Form sequentially (`1..N`) through the browser after approval. When using `fill_google_form.py`, confirm whether to keep default video recording (`--record-video true` -> `outputs/videos/`) or switch to lighter screenshots only (`--record-video false` -> `outputs/screenshots/`, recommended when `N >= 25`).
     - **Both (Mode A + Mode B)**: Export the full dataset/profiles and run sequential live form filling.
   - If the form has a required plain Email text field (no Google OAuth), ask whether the user will provide `N` secondary emails or prefers auto-generated synthetic persona emails (`fullname{suffix}@gmail.com`).
