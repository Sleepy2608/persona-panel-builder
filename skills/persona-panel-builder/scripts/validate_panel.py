#!/usr/bin/env python3
"""Validate persona panels and synthesized survey responses for quality and variance."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

REQUIRED_PERSONA_FIELDS = {
    "id",
    "display_name",
    "age",
    "age_band",
    "gender",
    "temperament",
    "domain_context",
    "behavioral_traits",
    "answering_guidance",
    "grounding_refs",
}


def load_records(path: Path, key: str) -> list[dict[str, Any]]:
    """Load records from either a JSON object/list or a JSONL file."""
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    if path.suffix.lower() == ".jsonl":
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    data = json.loads(text)
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and key in data and isinstance(data[key], list):
        return data[key]
    raise ValueError(f"Expected list or '{key}' array in {path}")


def validate_panel(personas: list[dict[str, Any]], expected_count: int | None = None) -> tuple[list[str], list[str]]:
    """Validate persona completeness, uniqueness, and temperament/age diversity."""
    errors: list[str] = []
    warnings: list[str] = []

    if not personas:
        return ["Persona panel is empty."], warnings

    if expected_count is not None and len(personas) != expected_count:
        errors.append(f"Expected {expected_count} personas, found {len(personas)}.")

    seen_ids: set[str] = set()
    seen_traits: set[str] = set()
    temperaments: Counter[str] = Counter()
    age_bands: Counter[str] = Counter()

    for idx, persona in enumerate(personas, start=1):
        missing = sorted(REQUIRED_PERSONA_FIELDS - set(persona.keys()))
        if missing:
            errors.append(f"Persona #{idx} ({persona.get('id', 'unknown')}) missing fields: {', '.join(missing)}")

        pid = str(persona.get("id", "")).strip()
        if pid in seen_ids:
            errors.append(f"Duplicate persona id: {pid}")
        seen_ids.add(pid)

        traits = str(persona.get("behavioral_traits", "")).strip().lower()
        if traits and traits in seen_traits:
            errors.append(f"Persona {pid} duplicates behavioral_traits from an earlier persona.")
        seen_traits.add(traits)

        refs = persona.get("grounding_refs", [])
        if not isinstance(refs, list) or not refs:
            warnings.append(f"Persona {pid} has no grounding_refs citations.")

        temperaments[str(persona.get("temperament", "unknown")).lower()] += 1
        age_bands[str(persona.get("age_band", "unknown"))] += 1

    if len(personas) >= 5 and len(temperaments) < 2:
        warnings.append("All personas share the same temperament; include demanding/skeptical profiles.")
    if len(personas) >= 5 and len(age_bands) < 2:
        warnings.append("All personas fall into a single age_band; check demographic spread.")

    return errors, warnings


def validate_responses(
    personas: list[dict[str, Any]],
    responses: list[dict[str, Any]],
    schema: dict[str, Any] | None = None,
) -> tuple[list[str], list[str]]:
    """Validate response completeness, adjacent X vs X-1 variance, and wording convergence."""
    errors: list[str] = []
    warnings: list[str] = []

    persona_map = {str(p.get("id")): p for p in personas}
    scale_questions: list[str] = []
    required_questions: list[str] = []
    question_map: dict[str, dict[str, Any]] = {}

    if schema:
        for sec in schema.get("sections", []):
            for q in sec.get("questions", []):
                qid = str(q.get("question_id"))
                question_map[qid] = q
                if q.get("required"):
                    required_questions.append(qid)
                if q.get("type") == "scale":
                    scale_questions.append(qid)

    prev_scale_vector: tuple[Any, ...] | None = None
    prev_pid: str | None = None
    neutral_count = 0
    total_scale_answers = 0
    seen_responses: set[str] = set()

    for row in responses:
        pid = str(row.get("persona_id", ""))
        if pid in seen_responses:
            errors.append(f"Duplicate response for persona_id: {pid}")
        seen_responses.add(pid)
        if pid not in persona_map:
            errors.append(f"Response references unknown persona_id: {pid}")
        answers = row.get("answers", {})
        if not isinstance(answers, dict):
            errors.append(f"Response for {pid} has invalid 'answers' object.")
            continue

        for req_id in required_questions:
            val = answers.get(req_id)
            if val is None or val == "" or val == [] or val == {}:
                errors.append(f"Persona {pid} missing required answer for {req_id}.")

        for qid, q in question_map.items():
            if q.get("type") != "grid":
                continue
            rows = q.get("rows", [])
            if not rows:
                errors.append(f"Grid {qid} has no row metadata; re-parse the form before filling.")
                continue
            val = answers.get(qid)
            if val in (None, "", {}) and not q.get("required"):
                continue
            if not isinstance(val, dict):
                errors.append(f"Persona {pid} grid {qid} must map row labels to choices.")
                continue
            labels = [r["text"] for r in rows]
            if len(set(labels)) != len(labels):
                errors.append(f"Grid {qid} has duplicate row labels; inspect the schema manually.")
            for label in set(val) - set(labels):
                errors.append(f"Persona {pid} grid {qid} has unknown row: {label}")
            for grid_row in rows:
                label = grid_row["text"]
                choice = val.get(label)
                if choice is None or choice == "":
                    if grid_row.get("required", q.get("required", False)):
                        errors.append(f"Persona {pid} grid {qid} missing required row: {label}")
                    continue
                allowed = grid_row.get("options", q.get("options", []))
                if not isinstance(choice, str) or (allowed and choice not in allowed):
                    errors.append(f"Persona {pid} grid {qid} has invalid choice for row: {label}")

        if scale_questions:
            vec = tuple(answers.get(qid) for qid in scale_questions)
            if prev_scale_vector is not None and vec == prev_scale_vector:
                warnings.append(
                    f"Adjacent respondents {prev_pid} and {pid} have identical Likert sequences (violates X vs X-1 rule)."
                )
            prev_scale_vector = vec
            prev_pid = pid

            for qid in scale_questions:
                val = answers.get(qid)
                if isinstance(val, (int, float)) or (isinstance(val, str) and val.isdigit()):
                    total_scale_answers += 1
                    if int(val) == 3:
                        neutral_count += 1

    if total_scale_answers > 0:
        neutral_ratio = neutral_count / total_scale_answers
        if neutral_ratio > 0.25:
            warnings.append(
                f"High neutral-midpoint ratio ({neutral_ratio:.1%}); review anti-neutrality rules."
            )

    # Wording audit: flag scale questions where demanding and agreeable personas converge identically.
    if scale_questions and responses:
        for qid in scale_questions:
            by_temp: dict[str, list[float]] = {}
            for row in responses:
                pid = str(row.get("persona_id", ""))
                temp = str(persona_map.get(pid, {}).get("temperament", "")).lower()
                val = row.get("answers", {}).get(qid)
                if isinstance(val, (int, float)) or (isinstance(val, str) and val.isdigit()):
                    by_temp.setdefault(temp, []).append(float(val))
            if "demanding" in by_temp and "agreeable" in by_temp:
                mean_dem = sum(by_temp["demanding"]) / len(by_temp["demanding"])
                mean_agr = sum(by_temp["agreeable"]) / len(by_temp["agreeable"])
                if abs(mean_dem - mean_agr) < 0.25:
                    warnings.append(
                        f"Wording audit notice on {qid}: demanding ({mean_dem:.2f}) and agreeable ({mean_agr:.2f}) converged closely."
                    )

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate persona panel and optional survey responses.")
    parser.add_argument("--panel", type=Path, required=True, help="Path to persona-panel.json or .jsonl")
    parser.add_argument("--expected-count", type=int, help="Expected number of personas N")
    parser.add_argument("--responses", type=Path, help="Optional path to responses.json")
    parser.add_argument("--schema", type=Path, help="Optional path to survey-schema.json")
    args = parser.parse_args()

    try:
        personas = load_records(args.panel, "personas")
        errors, warnings = validate_panel(personas, expected_count=args.expected_count)

        if args.responses:
            responses = load_records(args.responses, "responses")
            schema = json.loads(args.schema.read_text(encoding="utf-8")) if args.schema else None
            r_errors, r_warnings = validate_responses(personas, responses, schema)
            errors.extend(r_errors)
            warnings.extend(r_warnings)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    for warn in warnings:
        print(f"WARN: {warn}")
    for err in errors:
        print(f"ERROR: {err}", file=sys.stderr)

    if errors:
        return 1
    print(f"OK: Validated {len(personas)} persona(s) with {len(warnings)} warning(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
