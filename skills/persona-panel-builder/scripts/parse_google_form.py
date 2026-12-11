#!/usr/bin/env python3
"""Extract questions and options from a public Google Form into survey-schema.json."""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

GOOGLE_FORM_TYPE_MAP: dict[int, str] = {
    0: "short_text",
    1: "paragraph",
    2: "radio",
    3: "dropdown",
    4: "checkbox",
    5: "scale",
    7: "grid",
    9: "date",
    10: "time",
}

FB_LOAD_DATA_RE = re.compile(
    r"var\s+FB_PUBLIC_LOAD_DATA_\s*=\s*(\[.*?\])\s*;\s*</script>",
    re.DOTALL,
)


def fetch_form_html(url: str, timeout: int = 15) -> str:
    """Fetch HTML content from a public Google Form URL."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
            )
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def extract_fb_public_load_data(html: str) -> list[Any]:
    """Parse the embedded FB_PUBLIC_LOAD_DATA_ JSON array from Google Form HTML."""
    match = FB_LOAD_DATA_RE.search(html)
    if not match:
        raise ValueError(
            "Could not locate FB_PUBLIC_LOAD_DATA_. The form may require login, "
            "use a custom wrapper, or be unavailable."
        )
    return json.loads(match.group(1))


def parse_form_payload(payload: list[Any], source_url: str = "") -> dict[str, Any]:
    """Convert raw FB_PUBLIC_LOAD_DATA_ payload into the normalized survey schema."""
    form_meta = payload[1] if len(payload) > 1 and isinstance(payload[1], list) else []
    description = form_meta[0] if len(form_meta) > 0 and isinstance(form_meta[0], str) else ""
    raw_items = form_meta[1] if len(form_meta) > 1 and isinstance(form_meta[1], list) else []
    title = form_meta[8] if len(form_meta) > 8 and isinstance(form_meta[8], str) else ""
    if not title and len(payload) > 3 and isinstance(payload[3], str):
        title = payload[3]

    sections: list[dict[str, Any]] = []
    current_section: dict[str, Any] = {
        "section_id": "S1",
        "title": "General",
        "questions": [],
    }
    section_counter = 1
    question_counter = 1

    for item in raw_items:
        if not isinstance(item, list) or len(item) < 4:
            continue
        item_title = str(item[1] or "").strip()
        item_type_code = item[3]

        # Type 8 represents a section break / header in Google Forms.
        if item_type_code == 8:
            if current_section["questions"]:
                sections.append(current_section)
            section_counter += 1
            current_section = {
                "section_id": f"S{section_counter}",
                "title": item_title or f"Section {section_counter}",
                "questions": [],
            }
            continue

        if item_type_code not in GOOGLE_FORM_TYPE_MAP:
            continue

        q_type = GOOGLE_FORM_TYPE_MAP[item_type_code]
        answer_blocks = item[4] if len(item) > 4 and isinstance(item[4], list) else []
        first_block = answer_blocks[0] if answer_blocks and isinstance(answer_blocks[0], list) else []

        entry_num = first_block[0] if len(first_block) > 0 and first_block[0] is not None else None
        entry_id = f"entry.{entry_num}" if entry_num is not None else ""
        required = bool(first_block[2]) if len(first_block) > 2 else False

        options: list[str] = []
        raw_options = first_block[1] if len(first_block) > 1 and isinstance(first_block[1], list) else []
        for opt in raw_options:
            if isinstance(opt, list) and opt and opt[0] is not None:
                options.append(str(opt[0]))

        q_obj: dict[str, Any] = {
            "question_id": f"Q{question_counter}",
            "entry_id": entry_id,
            "text": item_title,
            "type": q_type,
            "required": required,
            "polarity": "neutral",
            "options": options,
        }

        if q_type == "grid":
            # Each row has its own entry ID and required flag, not just the first.
            q_obj["rows"] = []
            for block in answer_blocks:
                if not isinstance(block, list) or len(block) < 4:
                    raise ValueError(f"Malformed grid row in {item_title!r}; inspect the form manually.")
                labels = block[3] if isinstance(block[3], list) else []
                if block[0] is None or not labels or not str(labels[0]).strip():
                    raise ValueError(f"Missing grid row label or entry ID in {item_title!r}.")
                row_options = [str(o[0]) for o in (block[1] or []) if isinstance(o, list) and o and o[0] is not None]
                q_obj["rows"].append({
                    "text": str(labels[0]),
                    "entry_id": f"entry.{block[0]}",
                    "required": bool(block[2]),
                    "options": row_options,
                })
            if not q_obj["rows"]:
                raise ValueError(f"Grid {item_title!r} has no rows; inspect the form manually.")
            q_obj["required"] = any(row["required"] for row in q_obj["rows"])

        if q_type == "scale" and options:
            numeric_opts = [int(o) for o in options if o.lstrip("-").isdigit()]
            if numeric_opts:
                q_obj["scale_min"] = min(numeric_opts)
                q_obj["scale_max"] = max(numeric_opts)
            scale_labels = first_block[3] if len(first_block) > 3 and isinstance(first_block[3], list) else []
            if len(scale_labels) >= 2:
                q_obj["scale_labels"] = {
                    str(q_obj.get("scale_min", options[0])): str(scale_labels[0]),
                    str(q_obj.get("scale_max", options[-1])): str(scale_labels[1]),
                }

        current_section["questions"].append(q_obj)
        question_counter += 1

    if current_section["questions"] or not sections:
        sections.append(current_section)

    return {
        "survey_id": "google-form-import",
        "title": title or "Untitled Google Form",
        "description": description,
        "source_url": source_url,
        "language": "auto",
        "target_region": "Global",
        "sections": sections,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Parse a public Google Form into survey-schema.json.")
    parser.add_argument("url", nargs="?", default="", help="Public Google Form URL (viewform).")
    parser.add_argument("--html-file", type=Path, help="Optional local HTML file for offline parsing.")
    parser.add_argument("--output", type=Path, default=Path("survey-schema.json"), help="Output JSON path.")
    args = parser.parse_args()

    if not args.url and not args.html_file:
        parser.error("Provide either a Google Form URL or --html-file.")

    try:
        if args.html_file:
            html = args.html_file.read_text(encoding="utf-8")
        else:
            html = fetch_form_html(args.url)
        payload = extract_fb_public_load_data(html)
        schema = parse_form_payload(payload, source_url=args.url)
    except (urllib.error.URLError, ValueError, json.JSONDecodeError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(schema, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    total_q = sum(len(sec["questions"]) for sec in schema["sections"])
    print(f"Parsed {total_q} questions across {len(schema['sections'])} section(s) -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
