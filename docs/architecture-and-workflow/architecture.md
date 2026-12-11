# Architecture

`persona-panel-builder` separates deterministic data processing (Python scripts) from qualitative research synthesis and persona reasoning (AI agent instructions).

## 1. Two-Tier Platform Routing & Language Mirroring

1. **Language Mirroring & Locale Detection**:
   - Replies to the user (conversation, intake questions, `research-result.md`, and summary reports) always mirror the language of the user's question unless another output language is requested.
   - The prompt language, together with survey wording, currency, or place names, selects `--lang`, `--country`, and native-language search terms.
2. **Tier 1 - Fixed Global Baseline**:
   - Always queries `web`/`google` (including localized Google News RSS and Wikipedia/census stats), `reddit`, and `youtube` first using the matched `--lang` and `--country` flags.
   - Chosen for public availability, low login friction, and cross-regional coverage.
3. **Tier 2 - Locale-Aware Social Expansion**:
   - Expands to `facebook`, `threads`, `instagram`, `twitter`/`X`, and the regional forums matching the active locale (such as VOZ/TinhTe for Vietnam, Xiaohongshu/Bilibili/Zhihu for China, Kakaku/Yahoo! Chiebukuro for Japan, Naver/Kakao for South Korea, Pantip/Kaskus for SEA, Habr/Pikabu for Russia, or Reclame AQUI/Forocoches/Trustpilot for PT-BR/ES/FR).
4. **Opt-In Cross-Platform Sweep (OFF by Default)**:
   - Sweeping extra apps/platforms outside Tier 1 and the matched locale runs **only when the user explicitly asks** to search across multiple different platforms, while keeping capped post budgets and rate-limit stops.

## 2. Calibration & Anti-Repetition Design

- **Temperament Stratification**: Mirrors real-world complaint ratios (`agreeable`, `neutral_pragmatic`, `demanding`) instead of producing uniformly polite respondents.
- **Multi-Anchor Rationale-First Scale Calibration**: Writes a 1-sentence internal rationale from `domain_context` and `behavioral_traits`, then maps it against multiple nuance anchors per scale level to prevent level-4 clustering.
- **Cross-Section Differentiation**: Ensures each persona's `answering_guidance` differentiates across survey constructs (for example, rating usability higher than pricing fairness).
- **Adjacent-Respondent Variance (`X` vs `X-1`)**: Prevents consecutive respondents from copying identical Likert sequences across questions.
- **Soft Confidence Distribution**: Smooths discrete counts across adjacent scale points in `Summary_Stats` for small-`N` interpretation.
- **Questionnaire Wording Audit**: Flags scale items where `demanding` and `agreeable` personas converge abnormally, highlighting potentially leading or ambiguous wording.
