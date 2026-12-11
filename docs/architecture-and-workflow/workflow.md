# Workflow

## Six-Phase Pipeline

```text
[1. Survey Ingestion] --> [1.5 Intake Brainstorm] --> [2. Two-Tier Research]
         |                           |                          |
  survey-schema.json          N, temperament,           evidence-brief.json
                              audience, emails          research-result.md
                                                                |
[6. Wording Audit] <-- [5. Export / Live Fill] <-- [3-4. Panel & Synthesis]
         |                        |                             |
  convergence flags      CSV / JSON / .xlsx / MD        persona-panel.json
                         or sequential 1..N fill        responses.json
```

## Phase Breakdown

1. **Phase 1 - Full Survey Scan**: Extract every question and section of the Google Form or survey into `survey-schema.json` before searching or generating personas.
2. **Phase 1.5 - Interactive Parameter Brainstorm**: If sample size `N`, temperament mix, target demographics, or email handling are unspecified, align with the user first.
3. **Phase 2 - Real-World Grounding**: Run Tier 1 (`web`/`google`, `reddit`, `youtube`) and targeted Tier 2 (locale-aware social/forums) to produce `evidence-brief.json` and `research-result.md` (expanding to an opt-in cross-platform sweep across additional listed apps **only when explicitly requested by the user**, or triggering the No-Data Decision Gate if empty).
4. **Phase 3 - Persona Panel Generation**: Infer `N` grounded personas with `grounding_refs` and `evidence_snippets`, then validate diversity with `validate_panel.py`.
5. **Phase 4 - Calibrated Response Synthesis**: Synthesize consistent, non-repetitive answers per persona across all question types.
6. **Phase 5 - Export or Live Form Filling**: Export CSV, JSON, Excel (`.xlsx`), persona profiles (`.md`, `.txt`, `.docx`, `.pdf`), and A/B comparisons (`--compare`), or execute sequential `1..N` browser auto-submit when confirmed.
7. **Phase 6 - Verification & Wording Audit**: Run final validation, flag abnormal temperament convergence, and include Synthetic Data Disclosure.
