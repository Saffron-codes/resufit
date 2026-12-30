"""Experimental mismatch warnings; deliberately incomplete and not a production guard."""

from __future__ import annotations

import re

# A tiny fixture vocabulary exposes exact-skill behavior; it is not a skill ontology.
SKILLS = ("Jetpack Compose", "Kotlin", "Android", "Rust", "TalkBack", "Python")
SENIORITY = ("Staff", "Senior", "Principal", "Lead")
NUMBERS = re.compile(r"(?<!\w)\d+(?:\.\d+)?%?(?!\w)")


def mentioned(text: str, term: str) -> bool:
    return bool(re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, re.IGNORECASE))


def claim_warnings(draft: dict, records: list[dict]) -> list[dict]:
    by_id = {record["id"]: record["text"] for record in records}
    claims = []
    warnings = []
    for field in ("headline", "summary"):
        ids = draft[f"{field}_source_ids"]
        unknown = [source_id for source_id in ids if source_id not in by_id]
        if unknown:
            warnings.extend({"field": field, "code": "unknown_source", "token": source_id}
                            for source_id in unknown)
            continue
        claims.append((field, draft[field], "\n".join(by_id[source_id] for source_id in ids)))
    for index, highlight in enumerate(draft["highlights"]):
        ids = highlight["source_ids"]
        unknown = [source_id for source_id in ids if source_id not in by_id]
        if unknown:
            warnings.extend({"field": f"highlights[{index}]", "code": "unknown_source", "token": source_id}
                            for source_id in unknown)
            continue
        claims.append((f"highlights[{index}]", highlight["text"],
                       "\n".join(by_id[source_id] for source_id in ids)))

    for field, text, evidence in claims:
        for token in sorted(set(NUMBERS.findall(text)) - set(NUMBERS.findall(evidence))):
            warnings.append({"field": field, "code": "number_mismatch", "token": token})
        for term in SKILLS:
            if mentioned(text, term) and not mentioned(evidence, term):
                warnings.append({"field": field, "code": "skill_mismatch", "token": term})
        for term in SENIORITY:
            if mentioned(text, term) and not mentioned(evidence, term):
                warnings.append({"field": field, "code": "seniority_mismatch", "token": term})
    return warnings
