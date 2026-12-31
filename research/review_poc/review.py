"""In-memory, claim-by-claim review of a fictional backend draft."""

from __future__ import annotations

import sys
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "grounding_poc"))
from anchor_warnings import claim_warnings  # noqa: E402


class Review:
    """Keep human approval separate from the experimental warning signals."""

    def __init__(self, draft: dict, records: list[dict]):
        self._records = {}
        for record in records:
            source = record.get("id")
            if not isinstance(source, str) or not source.strip() or source in self._records:
                raise ValueError("Each record needs a unique, nonblank ID.")
            self._records[source] = deepcopy(record)

        self._draft = deepcopy(draft)
        self._approved = set()
        # Each field points to its owning object and the two keys edited together.
        if len(self._draft["highlights"]) > 20:
            raise ValueError("A draft can have at most 20 highlights.")
        self._fields = {
            name: (self._draft, name, f"{name}_source_ids")
            for name in ("headline", "summary")
        }
        for index, item in enumerate(self._draft["highlights"]):
            self._fields[f"highlights[{index}]"] = (item, "text", "source_ids")
        for field, (item, text_key, ids_key) in self._fields.items():
            self.edit(field, item[text_key], item[ids_key])

    def rows(self) -> list[dict]:
        warnings = claim_warnings(self._draft, list(self._records.values()))
        rows = []
        for field, (item, text_key, ids_key) in self._fields.items():
            ids = item[ids_key]
            rows.append({
                "field": field,
                "text": item[text_key],
                "source_ids": list(ids),
                "evidence": [deepcopy(self._records[source]) for source in ids],
                "warnings": [warning for warning in warnings if warning["field"] == field],
                "approved": field in self._approved,
            })
        return rows

    def edit(self, field: str, text: str, source_ids: list[str]) -> None:
        if field not in self._fields:
            raise ValueError("Unknown claim.")
        item, text_key, ids_key = self._fields[field]
        limit = 1000 if text_key == "text" else 2000
        if not isinstance(text, str) or not text.strip() or len(text) > limit:
            raise ValueError(f"Provide nonblank text of at most {limit} characters.")
        if (not isinstance(source_ids, list) or not source_ids
                or any(not isinstance(s, str) or s not in self._records for s in source_ids)):
            raise ValueError("Cite one or more retrieved record IDs.")
        item[text_key] = text
        item[ids_key] = list(source_ids)
        self._approved.discard(field)

    def remove_highlight(self, field: str) -> None:
        if field not in self._fields or not field.startswith("highlights["):
            raise ValueError("Choose an existing highlight to remove.")
        index = int(field[len("highlights["):-1])
        highlights = self._draft["highlights"]
        highlights.pop(index)
        # Move approval with the surviving claim, never with its previous slot.
        self._approved.discard(field)
        for position in range(index, len(highlights)):
            old = f"highlights[{position + 1}]"
            new = f"highlights[{position}]"
            self._fields[new] = self._fields[old]
            if old in self._approved:
                self._approved.remove(old)
                self._approved.add(new)
        del self._fields[f"highlights[{len(highlights)}]"]

    def approve(self, field: str) -> None:
        if field not in self._fields:
            raise ValueError("Unknown claim.")
        self._approved.add(field)

    def finish(self) -> dict:
        if self._approved != self._fields.keys():
            raise ValueError("Review and approve every claim before finishing.")
        return deepcopy(self._draft)
