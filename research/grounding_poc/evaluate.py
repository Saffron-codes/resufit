"""Offline grounding sanity check with fictional, manually labeled drafts."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "backend"))
from backend import RequestError, extract_output  # noqa: E402
from anchor_warnings import claim_warnings


def provider_response(draft: dict) -> dict:
    return {"status": "completed", "output": [{"type": "message", "content": [
        {"type": "output_text", "text": json.dumps(draft)}]}]}


def check_ids(draft: dict, records: list[dict]) -> bool:
    try:
        extract_output(provider_response(draft), {record["id"] for record in records})
    except RequestError:
        return False
    return True


def check_highlight_containment(draft: dict, records: list[dict]) -> bool:
    """Intentionally strict comparator, not a proposed production validator."""
    if not check_ids(draft, records):
        return False
    by_id = {record["id"]: record["text"].casefold() for record in records}
    return all(
        any(highlight["text"].casefold() in by_id[source_id]
            for source_id in highlight["source_ids"])
        for highlight in draft["highlights"]
    )


def evaluate(data: dict) -> dict:
    records = data["records"]
    rows = []
    for case in data["cases"]:
        warnings = claim_warnings(case["draft"], records)
        rows.append({
            "id": case["id"],
            "issue": case["issue"],
            "supported_label": case["supported"],
            "ids_accept": check_ids(case["draft"], records),
            "containment_accept": check_highlight_containment(case["draft"], records),
            "anchors_accept": not warnings,
            "anchor_warnings": warnings,
        })
    return {"cases": rows, "totals": {
        method: {
            "unsupported_rejected": sum(not row[f"{method}_accept"] for row in rows if not row["supported_label"]),
            "unsupported_total": sum(not row["supported_label"] for row in rows),
            "supported_accepted": sum(row[f"{method}_accept"] for row in rows if row["supported_label"]),
            "supported_total": sum(row["supported_label"] for row in rows),
        } for method in ("ids", "containment", "anchors")
    }}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", choices=("cases.json", "evaluation.json", "headline_summary.json"), default="cases.json")
    fixture = HERE / parser.parse_args().fixture
    print(json.dumps(evaluate(json.loads(fixture.read_text())), indent=2))
