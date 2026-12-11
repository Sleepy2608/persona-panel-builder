# Persona Schema & Anti-Repetition Rules

This reference defines the persona structure and calibration rules used to prevent both purely random answers and cloned LLM responses.

## 1. Persona Record Schema

Each persona in `persona-panel.json` (or `.jsonl`) must contain:

```json
{
  "id": "p001",
  "display_name": "Minh Nguyen",
  "secondary_display_name": "An Tran",
  "email": "minhnguyen1997@gmail.com",
  "age": 29,
  "age_band": "26-35",
  "age_group": "Young Adult",
  "gender": "Male",
  "nationality": "Vietnam",
  "region": "Ho Chi Minh City",
  "education": "Bachelor",
  "occupation": "Software Engineer",
  "income_bracket": "10-20M VND/month",
  "segment_label": "Pragmatic Daily Commuter",
  "temperament": "demanding",
  "decision_driver": "price_first",
  "response_style": "skeptical_blunt",
  "prior_experience": "heavy_user",
  "domain_context": "Uses ride-hailing 4 times/week; recently frustrated by surge pricing during rain.",
  "behavioral_traits": "Price-sensitive on surcharges, reads terms carefully, values punctuality over loyalty perks.",
  "answering_guidance": "Rate app reliability moderately (3-4), rate pricing fairness strictly (1-2), and keep open-text feedback blunt (1 sentence).",
  "grounding_refs": [
    "https://reddit.com/r/example/comments/123"
  ],
  "evidence_snippets": [
    {
      "platform": "reddit",
      "url": "https://reddit.com/r/example/comments/123",
      "quote": "Surge fees jump 2x whenever it rains even on short trips."
    }
  ],
  "submission_status": "pending",
  "submitted_at": ""
}
```

### Field Guidelines
- `temperament`: Must be one of `agreeable`, `neutral_pragmatic`, or `demanding`. Match the ratio observed in `evidence-brief.json` (typically 10-25% `demanding` in consumer surveys, never 0%).
- `decision_driver`: Primary factor shaping trade-offs (`price_first`, `quality_first`, `convenience_first`, or `trust_ethics_first`). Helps two respondents with similar demographics answer differently on price vs. quality items.
- `response_style`: Natural form-taking tone (`terse_casual`, `thoughtful_detailed`, or `skeptical_blunt`) controlling open-text length and directness.
- `prior_experience`: Familiarity with the topic (`heavy_user`, `occasional_user`, `churned_or_skeptic`, or `first_timer`).
- `secondary_display_name`: Optional alternate name when a form requests a respondent name after the initial pilot entries.
- `email`: Optional secondary email provided by the user, or a user-approved synthetic non-real Gmail derived from the persona's name (`fullname{suffix}@gmail.com`) when a form has a required email text field.
- `domain_context`: A concrete, topic-specific situation explaining *why* this persona holds their views.
- `answering_guidance`: Explicit section-level direction so the persona differentiates between survey constructs (e.g., high on UI usability, low on customer support).
- `grounding_refs` & `evidence_snippets`: Specific source URLs and short supporting quotes from Phase 2 research justifying why this persona holds their stance.
- `submission_status` & `submitted_at`: Optional Mode B tracking fields (`pending`, `submitted`, `skipped`, `failed`) so sequential `1..N` browser runs can resume cleanly if interrupted.

---

## 2. Multi-Anchor Rationale-First Scale Calibration

To avoid LLM central-tendency bias or excessive clustering at `4` on a 1-5 Likert scale:

1. **Write a 1-sentence internal rationale first** grounded in `domain_context` and `behavioral_traits`.
2. **Match the rationale against a Multi-Anchor Calibration Rubric** (multiple phrasing nuances per score level):
   - **Level 1 (Strongly Disagree)**: Explicit rejection, broken trust, active complaint, or hard refusal.
   - **Level 2 (Disagree)**: Skeptical pushback, unmet expectations, conditional dissatisfaction, or "not worth the cost".
   - **Level 3 (Neutral / Undecided)**: Genuinely conflicted or lacks direct exposure (use sparingly; target under 15% of Likert answers).
   - **Level 4 (Agree)**: Practical satisfaction, conditional endorsement ("works well overall, minor flaws"), or quiet acceptance.
   - **Level 5 (Strongly Agree)**: Enthusiastic advocacy, clear habit formation, or zero hesitation.

---

## 3. Anti-Neutrality, Polarity & Adjacent Variance Rules

1. **Polarity Check**: Before scoring an uncertain item, inspect its wording polarity:
   - `positive` item: `agreeable` personas lean `4-5`; `demanding` personas lean `2-3` if flawed.
   - `negative` (reverse-coded) item: `agreeable` personas lean `1-2`; `demanding` personas lean `4-5`.
2. **Cross-Section Differentiation**: Never assign identical scores across all sections of a multi-construct survey. At least two sections must differ in mean rating for every persona.
3. **Adjacent-Respondent Variance (`X` vs `X-1`)**: When respondent `X` is deciding between adjacent options (`4` vs `5`, or `1` vs `2`), do not mirror respondent `X-1`'s exact choice sequence across consecutive questions. Alternate naturally based on `domain_context`.
4. **Open-Text Realism**: Vary response length and style across personas (short 3-8 word casual phrases for busy/terse personas; 1-2 concrete sentences for detailed personas; empty if an optional text field is skipped by a hurried persona).
