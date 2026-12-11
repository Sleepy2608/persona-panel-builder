#!/usr/bin/env python3
"""Compute deterministic persona temperament and segment quotas from evidence-brief.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

DEFAULT_TEMPERAMENT_WEIGHTS: dict[str, float] = {
    "agreeable": 50.0,
    "neutral_pragmatic": 30.0,
    "demanding": 20.0,
}


def recommended_post_budget(count: int) -> int:
    """Return capped evidence post budget min(max(N * 2, 12), 40)."""
    return min(max(count * 2, 12), 40)


def allocate_largest_remainder(weights: dict[str, float], total: int) -> dict[str, int]:
    """Allocate integer counts summing exactly to total using the Largest Remainder Method."""
    if total <= 0:
        return {k: 0 for k in weights}
    cleaned = {k: max(0.0, float(v)) for k, v in weights.items()}
    weight_sum = sum(cleaned.values())
    if weight_sum <= 0:
        keys = list(cleaned.keys())
        base = total // len(keys)
        rem = total % len(keys)
        return {k: base + (1 if idx < rem else 0) for idx, k in enumerate(keys)}

    raw = {k: (v / weight_sum) * total for k, v in cleaned.items()}
    floors = {k: int(val) for k, val in raw.items()}
    remainder = total - sum(floors.values())
    ranked = sorted(raw.keys(), key=lambda k: (raw[k] - floors[k], cleaned[k]), reverse=True)
    for k in ranked[:remainder]:
        floors[k] += 1
    return floors


def plan_quotas(
    evidence: dict[str, Any],
    count: int,
    min_demanding_ratio: float = 0.1,
) -> dict[str, Any]:
    """Derive exact integer temperament and segment quotas grounded in evidence-brief.json."""
    if count <= 0:
        raise ValueError("Respondent count N must be a positive integer.")

    sentiment = evidence.get("sentiment_breakdown", {})
    counts = sentiment.get("counts", {}) if isinstance(sentiment, dict) else {}
    pcts = sentiment.get("percentages", {}) if isinstance(sentiment, dict) else {}

    source_map = pcts if sum(float(v) for v in pcts.values()) > 0 else counts
    if source_map and sum(float(v) for v in source_map.values()) > 0:
        temp_weights = {
            "agreeable": float(source_map.get("positive", 0.0)),
            "neutral_pragmatic": float(source_map.get("neutral_mixed", 0.0)),
            "demanding": float(source_map.get("negative", 0.0)),
        }
        weight_source = "evidence.sentiment_breakdown"
    else:
        temp_weights = dict(DEFAULT_TEMPERAMENT_WEIGHTS)
        weight_source = "default_fallback"

    temp_quotas = allocate_largest_remainder(temp_weights, count)

    # Ensure at least one critical/demanding respondent when N >= 5.
    if count >= 5 and temp_quotas.get("demanding", 0) == 0:
        target_dem = max(1, round(count * min_demanding_ratio))
        donor = max(["agreeable", "neutral_pragmatic"], key=lambda k: temp_quotas.get(k, 0))
        shift = min(target_dem, max(0, temp_quotas[donor] - 1))
        temp_quotas["demanding"] += shift
        temp_quotas[donor] -= shift

    segments = evidence.get("segments", [])
    segment_quotas: list[dict[str, Any]] = []
    if isinstance(segments, list) and segments:
        seg_weights = {
            str(seg.get("label", f"Segment {i}")): float(seg.get("share_pct", 0.0))
            for i, seg in enumerate(segments, start=1)
        }
        alloc = allocate_largest_remainder(seg_weights, count)
        for seg in segments:
            label = str(seg.get("label", ""))
            segment_quotas.append({
                "label": label,
                "share_pct": seg.get("share_pct", 0),
                "typical_temperament": seg.get("typical_temperament", "neutral_pragmatic"),
                "count": alloc.get(label, 0),
            })

    collected_items = len(evidence.get("items", [])) if isinstance(evidence.get("items"), list) else 0
    budget = recommended_post_budget(count)

    return {
        "target_count": count,
        "weight_source": weight_source,
        "temperament_quotas": temp_quotas,
        "segment_quotas": segment_quotas,
        "evidence_audit": {
            "collected_items": collected_items,
            "recommended_post_budget": budget,
            "coverage_status": "sufficient" if collected_items >= min(12, budget) else "thin",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Plan deterministic persona temperament and segment quotas from evidence-brief.json.")
    parser.add_argument("--evidence", type=Path, required=True, help="Path to evidence-brief.json")
    parser.add_argument("--count", type=int, required=True, help="Target persona count N")
    parser.add_argument("--min-demanding-ratio", type=float, default=0.1, help="Minimum demanding share when N >= 5 (default: 0.1)")
    parser.add_argument("--output", type=Path, default=Path("panel-quotas.json"), help="Output JSON path")
    args = parser.parse_args()

    try:
        evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
        plan = plan_quotas(evidence, count=args.count, min_demanding_ratio=args.min_demanding_ratio)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Planned quotas for N={args.count} -> {args.output} | temperaments={plan['temperament_quotas']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
