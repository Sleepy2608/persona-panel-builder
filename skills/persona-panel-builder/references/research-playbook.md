# Research Playbook: Query Design & Evidence Synthesis

Use this playbook to turn a survey's questions into targeted real-world queries and structured segment weights.

## 1. Extracting Research Angles from the Survey

Before searching, scan `survey-schema.json` and group questions into 3 to 5 themes:
1. **Core Usage & Habits**: How often do real people use this category, and in what situations?
2. **Value & Pricing Sensitivity**: What price tiers trigger pushback or abandonment?
3. **Quality, Trust & Risk**: What defects, hidden fees, privacy concerns, or bad experiences do users complain about?
4. **Alternatives & Switching**: What competitors or workarounds do skeptics prefer?
5. **Demographic / Regional Nuance**: How do age groups, income tiers, or local regulations shape expectations?

## 2. Query Templates by Platform

Replace `{topic}`, `{brand}`, `{city_or_country}`, and `{pain_point}` with terms from the survey:

- **Reddit**: `site:reddit.com "{topic}" (review OR worth it OR regret OR hate)`
- **YouTube**: `"{topic}" review OR honest opinion` (check both transcript and top viewer comments)
- **X / Threads**: `"{topic}" (overpriced OR disappointed OR love OR switched to)`
- **Local Forums / Facebook**: `"{topic}" "{city_or_country}" (review OR kinh nghiem OR danh gia OR worth)` (adapt keywords to the inferred survey language)
- **Market & Demographic Stats**: `"{topic}" "{city_or_country}" survey statistics demographics 2024..2026`

## 3. Distilling Findings into `evidence-brief.json`

Translate raw posts into quantified panel assumptions:
- **Segments (`3-5` distinct groups)**: Give each segment a `label`, `share_pct` (must sum to `100`), `typical_temperament` (`agreeable`, `neutral_pragmatic`, `demanding`), and `core_stance`.
- **Demographics**: Estimate realistic `age_band` and `income_bracket` ranges from the researched audience (avoid forcing equal 20/20/20/20 splits unless supported by data).
- **Verbatim Phrasing Bank**: Save 5-10 short authentic phrases or complaints (translated/adapted to the survey language) so open-text answers sound like real respondents rather than generic AI prose.

## 4. Writing `research-result.md`

Keep `research-result.md` scannable for the user:
1. **Research Scope**: Topic, inferred country/language, platforms checked, and date.
2. **Observed Sentiment Ratio**: Approximate positive / mixed / critical split across collected discussions.
3. **Segment Breakdown**: Table of discovered user segments, their share, and key motivations/objections.
4. **Recommended Follow-up Interview Questions**: Concrete questions the researcher should ask real customers to probe the top complaints uncovered online.
5. **Source Log**: Numbered list of platforms, titles, and URLs.
