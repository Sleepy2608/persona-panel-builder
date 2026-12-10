# Architecture & Workflow

`persona-panel-builder` separates deterministic data processing (Python scripts) from qualitative research synthesis and persona reasoning (AI agent instructions).

## 1. Six-Phase Pipeline

```text
[1. Survey Ingestion] --> [2. Two-Tier Research] --> [3. Persona Panel]
         |                         |                         |
  survey-schema.json      evidence-brief.json        persona-panel.json
                          research-result.md         (validated diversity)
                                                             |
[6. Wording Audit] <-- [5. Export / Live Fill] <-- [4. Calibrated Synthesis]
         |                         |                         |
  convergence flags       CSV / JSON / .xlsx          responses.json
```

---

## 2. Two-Tier Platform Routing (Phase 2)

1. **Tier 1 - Fixed Global Baseline**:
   - Always queries `web`/`google` (including localized Google News RSS and Wikipedia/census stats), `reddit`, and `youtube` first without waiting for language detection.
   - Chosen for public availability, low login friction, and cross-regional coverage.
2. **Tier 2 - Locale-Aware Social Expansion**:
   - Infers target country and language from the survey wording, currency, or place names.
   - Expands to `facebook`, `threads`, `instagram`, `twitter`/`X`, and regional forums (such as VOZ/TinhTe for Vietnam, Xiaohongshu/Bilibili/Zhihu for China, or Naver/Kakao for South Korea) when Tier 1 lacks local depth.

---

## 3. Calibration & Anti-Repetition Design (Phases 3-4)

- **Temperament Stratification**: Mirrors real-world complaint ratios (`agreeable`, `neutral_pragmatic`, `demanding`) instead of producing uniformly polite respondents.
- **Multi-Anchor Rationale-First Scale Calibration**: Writes a 1-sentence internal rationale from `domain_context` and `behavioral_traits`, then maps it against multiple nuance anchors per scale level to prevent level-4 clustering.
- **Cross-Section Differentiation**: Ensures each persona's `answering_guidance` differentiates across survey constructs (for example, rating usability higher than pricing fairness).
- **Adjacent-Respondent Variance (`X` vs `X-1`)**: Prevents consecutive respondents from copying identical Likert sequences across questions.
- **Soft Confidence Distribution**: Smooths discrete counts across adjacent scale points in `Summary_Stats` for small-`N` interpretation.
- **Questionnaire Wording Audit**: Flags scale items where `demanding` and `agreeable` personas converge abnormally, highlighting potentially leading or ambiguous wording.
