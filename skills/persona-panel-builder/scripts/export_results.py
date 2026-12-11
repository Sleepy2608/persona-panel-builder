#!/usr/bin/env python3
"""Export grounded personas, survey responses, summary stats, and optional Excel workbooks."""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Any

DISCLOSURE_TEXT = (
    "Synthetic Data Disclosure: These records represent AI-simulated personas grounded in "
    "public web discussions. Use for survey pre-testing, UX prototyping, and exploratory "
    "concept validation; do not present as human-collected clinical or IRB-certified data."
)


def load_json(path: Path) -> Any:
    """Load JSON file as UTF-8."""
    return json.loads(path.read_text(encoding="utf-8"))


def compute_soft_scale_distribution(values: list[int], scale_min: int = 1, scale_max: int = 5, sigma: float = 0.6) -> dict[str, float]:
    """Compute smoothed expected probability distribution across scale points for small N."""
    if not values:
        return {}
    totals = {k: 0.0 for k in range(scale_min, scale_max + 1)}
    for val in values:
        weights = {k: math.exp(-((k - val) ** 2) / (2 * sigma * sigma)) for k in range(scale_min, scale_max + 1)}
        w_sum = sum(weights.values()) or 1.0
        for k, w in weights.items():
            totals[k] += w / w_sum
    n = len(values)
    return {str(k): round(totals[k] / n, 4) for k in range(scale_min, scale_max + 1)}


def build_summary(schema: dict[str, Any], responses: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Aggregate per-question counts, means, and soft confidence distributions."""
    summary_rows: list[dict[str, Any]] = []
    for sec in schema.get("sections", []):
        for q in sec.get("questions", []):
            qid = str(q.get("question_id"))
            q_type = str(q.get("type", ""))
            raw_vals = [r.get("answers", {}).get(qid) for r in responses if qid in r.get("answers", {})]

            row: dict[str, Any] = {
                "question_id": qid,
                "section": sec.get("title", ""),
                "type": q_type,
                "text": q.get("text", ""),
                "response_count": len(raw_vals),
            }

            if q_type == "scale":
                nums = [int(v) for v in raw_vals if isinstance(v, (int, float)) or (isinstance(v, str) and v.isdigit())]
                s_min = int(q.get("scale_min", 1))
                s_max = int(q.get("scale_max", 5))
                row["mean"] = round(sum(nums) / len(nums), 3) if nums else None
                row["discrete_counts"] = dict(sorted(Counter(nums).items()))
                row["soft_distribution"] = compute_soft_scale_distribution(nums, s_min, s_max)
            elif q_type in {"radio", "dropdown", "checkbox"}:
                flat: list[str] = []
                for v in raw_vals:
                    if isinstance(v, list):
                        flat.extend(str(item) for item in v)
                    elif v is not None and v != "":
                        flat.append(str(v))
                row["discrete_counts"] = dict(Counter(flat))
            else:
                non_empty = [str(v) for v in raw_vals if v is not None and str(v).strip()]
                row["non_empty_text_count"] = len(non_empty)

            summary_rows.append(row)
    return summary_rows


def write_csv(
    out_path: Path,
    schema: dict[str, Any],
    personas: list[dict[str, Any]],
    responses: list[dict[str, Any]],
) -> None:
    """Write flattened respondent metadata and answers to UTF-8-BOM CSV."""
    persona_map = {str(p.get("id")): p for p in personas}
    q_ids = [
        str(q.get("question_id"))
        for sec in schema.get("sections", [])
        for q in sec.get("questions", [])
    ]
    headers = [
        "persona_id",
        "display_name",
        "email",
        "age_band",
        "gender",
        "region",
        "temperament",
        "segment_label",
        "grounding_refs",
        "submission_status",
        *q_ids,
    ]
    with out_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        for resp in responses:
            pid = str(resp.get("persona_id", ""))
            p = persona_map.get(pid, {})
            ans = resp.get("answers", {})
            refs = p.get("grounding_refs", [])
            row: dict[str, Any] = {
                "persona_id": pid,
                "display_name": p.get("display_name", ""),
                "email": p.get("email", ""),
                "age_band": p.get("age_band", ""),
                "gender": p.get("gender", ""),
                "region": p.get("region", ""),
                "temperament": p.get("temperament", ""),
                "segment_label": p.get("segment_label", ""),
                "grounding_refs": "; ".join(str(x) for x in refs) if isinstance(refs, list) else str(refs),
                "submission_status": p.get("submission_status", resp.get("submission_status", "")),
            }
            for qid in q_ids:
                val = ans.get(qid, "")
                row[qid] = "; ".join(str(x) for x in val) if isinstance(val, list) else val
            writer.writerow(row)


def build_ab_comparison(
    summary_a: list[dict[str, Any]],
    summary_b: list[dict[str, Any]],
    label_a: str = "Variant A",
    label_b: str = "Variant B",
) -> list[dict[str, Any]]:
    """Compare per-question summary stats between two response sets on the same schema."""
    map_b = {str(row.get("question_id")): row for row in summary_b}
    comp_rows: list[dict[str, Any]] = []
    for row_a in summary_a:
        qid = str(row_a.get("question_id"))
        row_b = map_b.get(qid, {})
        mean_a = row_a.get("mean")
        mean_b = row_b.get("mean")
        delta: float | None = None
        direction = "n/a"
        if isinstance(mean_a, (int, float)) and isinstance(mean_b, (int, float)):
            delta = round(float(mean_b) - float(mean_a), 3)
            if delta > 0.05:
                direction = f"{label_b} higher (+{delta})"
            elif delta < -0.05:
                direction = f"{label_a} higher ({delta})"
            else:
                direction = "tie"
        comp_rows.append({
            "question_id": qid,
            "section": row_a.get("section", ""),
            "type": row_a.get("type", ""),
            "text": row_a.get("text", ""),
            "mean_a": mean_a,
            "mean_b": mean_b,
            "mean_delta": delta,
            "direction": direction,
            "counts_a": row_a.get("discrete_counts", {}),
            "counts_b": row_b.get("discrete_counts", {}),
        })
    return comp_rows


def render_ab_comparison_markdown(
    comparison_rows: list[dict[str, Any]],
    survey_title: str = "",
    label_a: str = "Variant A",
    label_b: str = "Variant B",
) -> str:
    """Render an A/B comparison summary as Markdown."""
    title_suffix = f": {survey_title}" if survey_title else ""
    lines: list[str] = [
        f"# A/B Comparison Report{title_suffix}",
        "",
        f"> {DISCLOSURE_TEXT}",
        "",
        f"- **Baseline:** `{label_a}`",
        f"- **Challenger:** `{label_b}`",
        "",
        "## Question-by-Question Comparison",
        "",
        f"| Question | Type | {label_a} Mean | {label_b} Mean | Delta (B - A) | Direction |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for row in comparison_rows:
        m_a = row["mean_a"] if row["mean_a"] is not None else "-"
        m_b = row["mean_b"] if row["mean_b"] is not None else "-"
        d_str = f"{row['mean_delta']:+.3f}" if isinstance(row["mean_delta"], (int, float)) else "-"
        lines.append(
            f"| {row['question_id']}: {row['text']} | `{row['type']}` | {m_a} | {m_b} | {d_str} | {row['direction']} |"
        )
    lines.append("")
    return "\n".join(lines)


def write_xlsx(
    out_path: Path,
    schema: dict[str, Any],
    personas: list[dict[str, Any]],
    responses: list[dict[str, Any]],
    summary_rows: list[dict[str, Any]],
    evidence: dict[str, Any] | None,
    comparison_rows: list[dict[str, Any]] | None = None,
    label_a: str = "Variant A",
    label_b: str = "Variant B",
) -> bool:
    """Write multi-sheet Excel workbook if openpyxl is installed."""
    try:
        import openpyxl  # type: ignore[import-not-found]
    except ImportError:
        print(
            "WARN: openpyxl is not installed; skipped .xlsx export. Install with: pip install openpyxl",
            file=sys.stderr,
        )
        return False

    wb = openpyxl.Workbook()

    # Sheet 1: Research_Findings
    ws_research = wb.active
    ws_research.title = "Research_Findings"
    ws_research.append(["Disclosure", DISCLOSURE_TEXT])
    if evidence and evidence.get("fetched_at"):
        ws_research.append(["Fetched At (UTC)", evidence.get("fetched_at", "")])
    ws_research.append([])
    ws_research.append(["Type", "Label / Title", "Share / Sentiment / Date", "Details / URL"])
    if evidence:
        sentiment = evidence.get("sentiment_breakdown", {})
        counts = sentiment.get("counts", {})
        pcts = sentiment.get("percentages", {})
        if counts:
            ws_research.append([
                "Sentiment",
                "Overall Breakdown",
                f"pos={pcts.get('positive', 0)}% | neg={pcts.get('negative', 0)}% | neutral={pcts.get('neutral_mixed', 0)}%",
                json.dumps(counts, ensure_ascii=False),
            ])
        for theme in evidence.get("key_themes", []):
            ws_research.append([
                "Theme",
                theme.get("name", theme) if isinstance(theme, dict) else str(theme),
                theme.get("sentiment", "") if isinstance(theme, dict) else "",
                theme.get("summary", "") if isinstance(theme, dict) else "",
            ])
        for seg in evidence.get("segments", []):
            ws_research.append([
                "Segment",
                seg.get("label", ""),
                f"{seg.get('share_pct', '')}% ({seg.get('typical_temperament', '')})",
                seg.get("core_stance", ""),
            ])
        for src in evidence.get("sources", []):
            meta_parts = [p for p in [src.get("platform", ""), src.get("sentiment", ""), src.get("published_at", "")] if p]
            ws_research.append([
                "Source",
                src.get("title", ""),
                " | ".join(meta_parts),
                src.get("url", ""),
            ])
        for item in evidence.get("items", []):
            for tbl in item.get("tables", []):
                ws_research.append([
                    "Table",
                    f"{item.get('title', 'Web Table')} (#{tbl.get('table_index', 1)})",
                    f"{tbl.get('row_count', 0)} rows",
                    ", ".join(str(h) for h in tbl.get("headers", [])),
                ])

    def _excel_cell(val: Any) -> Any:
        if isinstance(val, list):
            return "; ".join(str(x) for x in val)
        if isinstance(val, dict):
            return json.dumps(val, ensure_ascii=False)
        return val

    # Sheet 2: Personas
    ws_personas = wb.create_sheet("Personas")
    p_headers = [
        "id", "display_name", "email", "age", "age_band", "gender", "region",
        "occupation", "income_bracket", "segment_label", "temperament",
        "decision_driver", "response_style", "prior_experience",
        "domain_context", "behavioral_traits", "answering_guidance",
        "grounding_refs", "evidence_snippets", "submission_status", "submitted_at",
    ]
    ws_personas.append(p_headers)
    for p in personas:
        ws_personas.append([_excel_cell(p.get(h, "")) for h in p_headers])

    # Sheet 3: Survey_Responses
    ws_resp = wb.create_sheet("Survey_Responses")
    q_ids = [
        str(q.get("question_id"))
        for sec in schema.get("sections", [])
        for q in sec.get("questions", [])
    ]
    ws_resp.append(["persona_id", *q_ids])
    for r in responses:
        ans = r.get("answers", {})
        ws_resp.append([
            r.get("persona_id", ""),
            *[_excel_cell(ans.get(qid, "")) for qid in q_ids],
        ])

    # Sheet 4: Summary_Stats
    ws_stats = wb.create_sheet("Summary_Stats")
    ws_stats.append([
        "question_id", "section", "type", "response_count",
        "mean", "discrete_counts", "soft_distribution",
    ])
    for s in summary_rows:
        ws_stats.append([
            s.get("question_id", ""),
            s.get("section", ""),
            s.get("type", ""),
            s.get("response_count", 0),
            s.get("mean", ""),
            json.dumps(s.get("discrete_counts", {}), ensure_ascii=False),
            json.dumps(s.get("soft_distribution", {}), ensure_ascii=False),
        ])

    # Optional Sheet 5: AB_Comparison
    if comparison_rows:
        ws_comp = wb.create_sheet("AB_Comparison")
        ws_comp.append([
            "question_id", "section", "type", "text",
            f"{label_a}_mean", f"{label_b}_mean", "mean_delta", "direction",
            f"{label_a}_counts", f"{label_b}_counts",
        ])
        for c in comparison_rows:
            ws_comp.append([
                c.get("question_id", ""),
                c.get("section", ""),
                c.get("type", ""),
                c.get("text", ""),
                c.get("mean_a", ""),
                c.get("mean_b", ""),
                c.get("mean_delta", ""),
                c.get("direction", ""),
                json.dumps(c.get("counts_a", {}), ensure_ascii=False),
                json.dumps(c.get("counts_b", {}), ensure_ascii=False),
            ])

    wb.save(out_path)
    return True


def _format_traits(val: Any) -> str:
    """Format behavioral_traits cleanly whether stored as a list or string."""
    if isinstance(val, list):
        return "; ".join(str(x) for x in val if str(x).strip())
    return str(val or "")


def _format_profile_axes(persona: dict[str, Any]) -> str:
    """Format optional behavioral axes (decision_driver, response_style, prior_experience)."""
    parts: list[str] = []
    if persona.get("decision_driver"):
        parts.append(f"Driver: {persona['decision_driver']}")
    if persona.get("response_style"):
        parts.append(f"Style: {persona['response_style']}")
    if persona.get("prior_experience"):
        parts.append(f"Experience: {persona['prior_experience']}")
    return " | ".join(parts)


def merge_submission_log(
    personas: list[dict[str, Any]],
    responses: list[dict[str, Any]],
    ledger: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Return copies of personas and responses merged with submission-log.json statuses."""
    latest: dict[str, dict[str, Any]] = {}
    for entry in ledger.get("submissions", []):
        if not isinstance(entry, dict) or not entry.get("persona_id"):
            continue
        pid = str(entry["persona_id"])
        prev = latest.get(pid)
        # Preserve confirmed submitted status over any earlier or non-submitted attempts.
        if prev and prev.get("status") == "submitted" and entry.get("status") != "submitted":
            continue
        latest[pid] = entry

    merged_personas: list[dict[str, Any]] = []
    for p in personas:
        cloned = dict(p)
        pid = str(cloned.get("id", ""))
        if pid in latest:
            entry = latest[pid]
            cloned["submission_status"] = entry.get("status", cloned.get("submission_status", ""))
            ts = entry.get("confirmed_at") or entry.get("submit_clicked_at") or entry.get("started_at") or ""
            if ts:
                cloned["submitted_at"] = ts
        merged_personas.append(cloned)

    merged_responses: list[dict[str, Any]] = []
    for r in responses:
        cloned = dict(r)
        pid = str(cloned.get("persona_id", ""))
        if pid in latest:
            entry = latest[pid]
            cloned["submission_status"] = entry.get("status", cloned.get("submission_status", ""))
            ts = entry.get("confirmed_at") or entry.get("submit_clicked_at") or entry.get("started_at") or ""
            if ts:
                cloned["submitted_at"] = ts
        merged_responses.append(cloned)

    return merged_personas, merged_responses


def render_personas_markdown(personas: list[dict[str, Any]], survey_title: str = "") -> str:
    """Render grounded persona profiles into a structured Markdown document."""
    title_suffix = f": {survey_title}" if survey_title else ""
    lines: list[str] = [
        f"# Persona Profiles{title_suffix}",
        "",
        f"> {DISCLOSURE_TEXT}",
        "",
        f"- **Total Personas:** {len(personas)}",
        "",
        "## Overview",
        "",
        "| ID | Name | Age Band | Gender | Occupation | Segment | Temperament |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for p in personas:
        lines.append(
            f"| {p.get('id', '')} | {p.get('display_name', '')} | {p.get('age_band', '')} | "
            f"{p.get('gender', '')} | {p.get('occupation', '')} | {p.get('segment_label', '')} | "
            f"`{p.get('temperament', '')}` |"
        )

    lines.extend(["", "## Detailed Persona Cards", ""])
    for p in personas:
        lines.append(f"### {p.get('id', '')}: {p.get('display_name', 'Unnamed')} (`{p.get('temperament', '')}`)")
        if p.get("email"):
            lines.append(f"- **Email:** {p.get('email')}")
        lines.append(
            f"- **Demographics:** Age {p.get('age', '')} ({p.get('age_band', '')}), "
            f"{p.get('gender', '')}, {p.get('region', '')}, {p.get('education', '')}, "
            f"{p.get('occupation', '')}, Income: {p.get('income_bracket', '')}"
        )
        lines.append(f"- **Segment:** {p.get('segment_label', '')}")
        axes = _format_profile_axes(p)
        if axes:
            lines.append(f"- **Behavioral Axes:** {axes}")
        lines.append(f"- **Domain Context:** {p.get('domain_context', '')}")
        lines.append(f"- **Behavioral Traits:** {_format_traits(p.get('behavioral_traits', ''))}")
        lines.append(f"- **Answering Guidance:** {p.get('answering_guidance', '')}")
        if p.get("submission_status"):
            lines.append(f"- **Submission Status:** `{p.get('submission_status')}`")
        refs = p.get("grounding_refs", [])
        if refs:
            lines.append("- **Grounding References:**")
            for ref in refs:
                lines.append(f"  - {ref}")
        snippets = p.get("evidence_snippets", [])
        if snippets:
            lines.append("- **Evidence Snippets:**")
            for sn in snippets:
                if isinstance(sn, dict):
                    lines.append(f"  - [{sn.get('platform', 'web')}] \"{sn.get('quote', '')}\" ({sn.get('url', '')})")
                else:
                    lines.append(f"  - {sn}")
        lines.append("")
    return "\n".join(lines)


def render_personas_text(personas: list[dict[str, Any]], survey_title: str = "") -> str:
    """Render grounded persona profiles into a structured plain-text document matching Markdown."""
    header = f"PERSONA PROFILES{': ' + survey_title if survey_title else ''}"
    lines: list[str] = [
        header,
        "=" * len(header),
        "",
        DISCLOSURE_TEXT,
        "",
        f"Total Personas: {len(personas)}",
        "",
        "OVERVIEW",
        "--------",
    ]

    cols = ["ID", "Name", "Age Band", "Gender", "Occupation", "Segment", "Temperament"]
    rows = [
        [
            str(p.get("id", "")),
            str(p.get("display_name", "")),
            str(p.get("age_band", "")),
            str(p.get("gender", "")),
            str(p.get("occupation", "")),
            str(p.get("segment_label", "")),
            str(p.get("temperament", "")),
        ]
        for p in personas
    ]
    widths = [max(len(cols[i]), *(len(r[i]) for r in rows)) if rows else len(cols[i]) for i in range(len(cols))]
    fmt = " | ".join(f"{{:<{w}}}" for w in widths)
    lines.append(fmt.format(*cols))
    lines.append("-+-".join("-" * w for w in widths))
    for r in rows:
        lines.append(fmt.format(*r))

    lines.extend(["", "DETAILED PERSONA CARDS", "----------------------", ""])
    for p in personas:
        card_title = f"[{p.get('id', '')}] {p.get('display_name', 'Unnamed')} ({p.get('temperament', '')})"
        lines.append(card_title)
        if p.get("email"):
            lines.append(f"  - Email: {p.get('email')}")
        lines.append(
            f"  - Demographics: Age {p.get('age', '')} ({p.get('age_band', '')}), "
            f"{p.get('gender', '')}, {p.get('region', '')}, {p.get('education', '')}, "
            f"{p.get('occupation', '')}, Income: {p.get('income_bracket', '')}"
        )
        lines.append(f"  - Segment: {p.get('segment_label', '')}")
        axes = _format_profile_axes(p)
        if axes:
            lines.append(f"  - Behavioral Axes: {axes}")
        lines.append(f"  - Domain Context: {p.get('domain_context', '')}")
        lines.append(f"  - Behavioral Traits: {_format_traits(p.get('behavioral_traits', ''))}")
        lines.append(f"  - Answering Guidance: {p.get('answering_guidance', '')}")
        if p.get("submission_status"):
            lines.append(f"  - Submission Status: {p.get('submission_status')}")
        refs = p.get("grounding_refs", [])
        if refs:
            lines.append("  - Grounding References:")
            for ref in refs:
                lines.append(f"      * {ref}")
        snippets = p.get("evidence_snippets", [])
        if snippets:
            lines.append("  - Evidence Snippets:")
            for sn in snippets:
                if isinstance(sn, dict):
                    lines.append(f"      * [{sn.get('platform', 'web')}] \"{sn.get('quote', '')}\" ({sn.get('url', '')})")
                else:
                    lines.append(f"      * {sn}")
        lines.append("")
    return "\n".join(lines) + "\n"


def write_persona_docx(out_path: Path, personas: list[dict[str, Any]], survey_title: str = "") -> bool:
    """Write persona profiles to a .docx file if python-docx is installed."""
    try:
        from docx import Document  # type: ignore[import-not-found]
    except ImportError:
        print(
            "WARN: python-docx is not installed; skipped .docx export. Install with: pip install python-docx",
            file=sys.stderr,
        )
        return False

    doc = Document()
    doc.add_heading(f"Persona Profiles{': ' + survey_title if survey_title else ''}", level=1)
    doc.add_paragraph(DISCLOSURE_TEXT)
    for p in personas:
        doc.add_heading(f"{p.get('id', '')}: {p.get('display_name', 'Unnamed')} ({p.get('temperament', '')})", level=2)
        if p.get("email"):
            doc.add_paragraph(f"Email: {p.get('email')}")
        doc.add_paragraph(
            f"Demographics: Age {p.get('age', '')} ({p.get('age_band', '')}), "
            f"{p.get('gender', '')}, {p.get('region', '')}, {p.get('occupation', '')}"
        )
        doc.add_paragraph(f"Segment: {p.get('segment_label', '')}")
        axes = _format_profile_axes(p)
        if axes:
            doc.add_paragraph(f"Behavioral Axes: {axes}")
        doc.add_paragraph(f"Domain Context: {p.get('domain_context', '')}")
        doc.add_paragraph(f"Behavioral Traits: {_format_traits(p.get('behavioral_traits', ''))}")
        doc.add_paragraph(f"Answering Guidance: {p.get('answering_guidance', '')}")
        refs = p.get("grounding_refs", [])
        if refs:
            doc.add_paragraph(f"Grounding References: {'; '.join(str(r) for r in refs)}")
    doc.save(out_path)
    return True


def write_persona_pdf(out_path: Path, personas: list[dict[str, Any]], survey_title: str = "") -> bool:
    """Write persona profiles to a structured .pdf file matching the Markdown layout."""
    try:
        from xml.sax.saxutils import escape
        from reportlab.lib import colors  # type: ignore[import-not-found]
        from reportlab.lib.pagesizes import letter  # type: ignore[import-not-found]
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet  # type: ignore[import-not-found]
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle  # type: ignore[import-not-found]
    except ImportError:
        print(
            "WARN: reportlab is not installed; skipped .pdf export. Install with: pip install reportlab",
            file=sys.stderr,
        )
        return False

    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=letter,
        leftMargin=42,
        rightMargin=42,
        topMargin=42,
        bottomMargin=42,
    )
    styles = getSampleStyleSheet()
    body_style = ParagraphStyle(
        "PersonaBody",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13.5,
        spaceAfter=4,
    )
    bullet_style = ParagraphStyle(
        "PersonaBullet",
        parent=body_style,
        leftIndent=14,
        spaceAfter=2.5,
    )
    sub_bullet_style = ParagraphStyle(
        "PersonaSubBullet",
        parent=body_style,
        leftIndent=28,
        spaceAfter=2,
    )
    quote_style = ParagraphStyle(
        "PersonaQuote",
        parent=body_style,
        fontName="Helvetica-Oblique",
        textColor=colors.HexColor("#444444"),
        leftIndent=10,
        spaceAfter=8,
    )
    cell_style = ParagraphStyle(
        "PersonaCell",
        parent=styles["Normal"],
        fontSize=8.2,
        leading=10.5,
    )
    header_cell_style = ParagraphStyle(
        "PersonaHeaderCell",
        parent=cell_style,
        fontName="Helvetica-Bold",
        textColor=colors.white,
    )

    title_suffix = f": {survey_title}" if survey_title else ""
    story: list[Any] = [
        Paragraph(escape(f"Persona Profiles{title_suffix}"), styles["Title"]),
        Spacer(1, 4),
        Paragraph(escape(DISCLOSURE_TEXT), quote_style),
        Paragraph(f"<b>Total Personas:</b> {len(personas)}", body_style),
        Spacer(1, 6),
        Paragraph("Overview", styles["Heading2"]),
        Spacer(1, 4),
    ]

    # Overview table matching Markdown
    headers = ["ID", "Name", "Age Band", "Gender", "Occupation", "Segment", "Temperament"]
    table_data: list[list[Any]] = [[Paragraph(escape(h), header_cell_style) for h in headers]]
    for p in personas:
        table_data.append([
            Paragraph(escape(str(p.get("id", ""))), cell_style),
            Paragraph(escape(str(p.get("display_name", ""))), cell_style),
            Paragraph(escape(str(p.get("age_band", ""))), cell_style),
            Paragraph(escape(str(p.get("gender", ""))), cell_style),
            Paragraph(escape(str(p.get("occupation", ""))), cell_style),
            Paragraph(escape(str(p.get("segment_label", ""))), cell_style),
            Paragraph(escape(str(p.get("temperament", ""))), cell_style),
        ])
    col_widths = [36, 90, 52, 46, 138, 76, 90]
    overview_table = Table(table_data, colWidths=col_widths, repeatRows=1)
    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F9FB")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D0D7DE")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(overview_table)
    story.append(Spacer(1, 10))
    story.append(Paragraph("Detailed Persona Cards", styles["Heading2"]))
    story.append(Spacer(1, 4))

    for p in personas:
        card_heading = f"{p.get('id', '')}: {p.get('display_name', 'Unnamed')} ({p.get('temperament', '')})"
        story.append(Paragraph(escape(card_heading), styles["Heading3"]))
        if p.get("email"):
            story.append(Paragraph(f"• <b>Email:</b> {escape(str(p.get('email')))}", bullet_style))
        demo_text = (
            f"Age {p.get('age', '')} ({p.get('age_band', '')}), "
            f"{p.get('gender', '')}, {p.get('region', '')}, {p.get('education', '')}, "
            f"{p.get('occupation', '')}, Income: {p.get('income_bracket', '')}"
        )
        story.append(Paragraph(f"• <b>Demographics:</b> {escape(demo_text)}", bullet_style))
        story.append(Paragraph(f"• <b>Segment:</b> {escape(str(p.get('segment_label', '')))}", bullet_style))
        axes = _format_profile_axes(p)
        if axes:
            story.append(Paragraph(f"• <b>Behavioral Axes:</b> {escape(axes)}", bullet_style))
        story.append(Paragraph(f"• <b>Domain Context:</b> {escape(str(p.get('domain_context', '')))}", bullet_style))
        story.append(Paragraph(f"• <b>Behavioral Traits:</b> {escape(_format_traits(p.get('behavioral_traits', '')))}", bullet_style))
        story.append(Paragraph(f"• <b>Answering Guidance:</b> {escape(str(p.get('answering_guidance', '')))}", bullet_style))
        if p.get("submission_status"):
            story.append(Paragraph(f"• <b>Submission Status:</b> {escape(str(p.get('submission_status')))}", bullet_style))
        refs = p.get("grounding_refs", [])
        if refs:
            story.append(Paragraph("• <b>Grounding References:</b>", bullet_style))
            for ref in refs:
                story.append(Paragraph(f"- {escape(str(ref))}", sub_bullet_style))
        snippets = p.get("evidence_snippets", [])
        if snippets:
            story.append(Paragraph("• <b>Evidence Snippets:</b>", bullet_style))
            for sn in snippets:
                if isinstance(sn, dict):
                    sn_text = f"[{sn.get('platform', 'web')}] \"{sn.get('quote', '')}\" ({sn.get('url', '')})"
                else:
                    sn_text = str(sn)
                story.append(Paragraph(f"- {escape(sn_text)}", sub_bullet_style))
        story.append(Spacer(1, 6))

    doc.build(story)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Export survey responses to CSV, JSON, summary, and optional Excel/persona docs.")
    parser.add_argument("--schema", type=Path, required=True, help="Path to survey-schema.json")
    parser.add_argument("--panel", type=Path, required=True, help="Path to persona-panel.json")
    parser.add_argument("--responses", type=Path, required=True, help="Path to responses.json")
    parser.add_argument("--evidence", type=Path, help="Optional path to evidence-brief.json")
    parser.add_argument("--submission-log", type=Path, help="Optional path to fill_google_form.py submission-log.json")
    parser.add_argument("--out-dir", type=Path, default=Path("outputs"), help="Output directory")
    parser.add_argument("--xlsx", action="store_true", help="Also generate survey-output.xlsx")
    parser.add_argument("--persona-md", action="store_true", help="Also generate personas-profile.md")
    parser.add_argument("--persona-txt", action="store_true", help="Also generate personas-profile.txt")
    parser.add_argument("--persona-docx", action="store_true", help="Also generate personas-profile.docx (requires python-docx)")
    parser.add_argument("--persona-pdf", action="store_true", help="Also generate personas-profile.pdf (requires reportlab)")
    parser.add_argument("--compare", type=Path, help="Optional Variant B responses.json for A/B comparison report")
    parser.add_argument("--label-a", default="Variant A", help="Display label for baseline --responses")
    parser.add_argument("--label-b", default="Variant B", help="Display label for challenger --compare")
    args = parser.parse_args()

    try:
        schema = load_json(args.schema)
        panel_raw = load_json(args.panel)
        personas = panel_raw.get("personas", panel_raw) if isinstance(panel_raw, dict) else panel_raw
        resp_raw = load_json(args.responses)
        responses = resp_raw.get("responses", resp_raw) if isinstance(resp_raw, dict) else resp_raw
        evidence = load_json(args.evidence) if args.evidence and args.evidence.exists() else None
        if args.submission_log and args.submission_log.exists():
            ledger = load_json(args.submission_log)
            personas, responses = merge_submission_log(personas, responses, ledger)
        compare_responses: list[dict[str, Any]] | None = None
        if args.compare:
            comp_raw = load_json(args.compare)
            compare_responses = comp_raw.get("responses", comp_raw) if isinstance(comp_raw, dict) else comp_raw
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    args.out_dir.mkdir(parents=True, exist_ok=True)
    summary_rows = build_summary(schema, responses)
    comparison_rows: list[dict[str, Any]] | None = None
    if compare_responses is not None:
        summary_b = build_summary(schema, compare_responses)
        comparison_rows = build_ab_comparison(summary_rows, summary_b, label_a=args.label_a, label_b=args.label_b)

    csv_path = args.out_dir / "responses.csv"
    write_csv(csv_path, schema, personas, responses)

    persona_map = {str(p.get("id")): p for p in personas}
    enriched_responses: list[dict[str, Any]] = []
    for resp in responses:
        pid = str(resp.get("persona_id", ""))
        p = persona_map.get(pid, {})
        item = dict(resp)
        if "email" not in item and p.get("email"):
            item["email"] = p.get("email", "")
        if "grounding_refs" not in item:
            item["grounding_refs"] = p.get("grounding_refs", [])
        if "evidence_snippets" not in item and p.get("evidence_snippets"):
            item["evidence_snippets"] = p.get("evidence_snippets", [])
        if "submission_status" not in item and p.get("submission_status"):
            item["submission_status"] = p.get("submission_status", "")
        if "submitted_at" not in item and p.get("submitted_at"):
            item["submitted_at"] = p.get("submitted_at", "")
        enriched_responses.append(item)

    json_path = args.out_dir / "responses.json"
    json_path.write_text(
        json.dumps(
            {
                "disclosure": DISCLOSURE_TEXT,
                "survey_id": schema.get("survey_id", ""),
                "response_count": len(enriched_responses),
                "summary": summary_rows,
                "responses": enriched_responses,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    if args.xlsx:
        xlsx_path = args.out_dir / "survey-output.xlsx"
        created = write_xlsx(
            xlsx_path,
            schema,
            personas,
            responses,
            summary_rows,
            evidence,
            comparison_rows=comparison_rows,
            label_a=args.label_a,
            label_b=args.label_b,
        )
        if created:
            print(f"Exported Excel workbook -> {xlsx_path}")

    survey_title = str(schema.get("title", ""))
    if comparison_rows is not None:
        comp_path = args.out_dir / "comparison-report.md"
        comp_path.write_text(
            render_ab_comparison_markdown(comparison_rows, survey_title=survey_title, label_a=args.label_a, label_b=args.label_b),
            encoding="utf-8",
        )
        print(f"Exported A/B comparison report -> {comp_path}")
    if args.persona_md:
        md_path = args.out_dir / "personas-profile.md"
        md_path.write_text(render_personas_markdown(personas, survey_title=survey_title), encoding="utf-8")
        print(f"Exported persona Markdown -> {md_path}")

    if args.persona_txt:
        txt_path = args.out_dir / "personas-profile.txt"
        txt_path.write_text(render_personas_text(personas, survey_title=survey_title), encoding="utf-8")
        print(f"Exported persona TXT -> {txt_path}")

    if args.persona_docx:
        docx_path = args.out_dir / "personas-profile.docx"
        if write_persona_docx(docx_path, personas, survey_title=survey_title):
            print(f"Exported persona DOCX -> {docx_path}")

    if args.persona_pdf:
        pdf_path = args.out_dir / "personas-profile.pdf"
        if write_persona_pdf(pdf_path, personas, survey_title=survey_title):
            print(f"Exported persona PDF -> {pdf_path}")

    print(f"Exported CSV -> {csv_path} and JSON -> {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
