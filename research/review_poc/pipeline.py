"""Offline Stage 4 replay using only the held-out fictional corpus."""

import json
import sys
from pathlib import Path

RESEARCH = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RESEARCH))
sys.path.insert(0, str(RESEARCH.parent / "backend"))
from backend import extract_output, provider_payload, validate_request  # noqa: E402
from retrieval_poc.evaluate import lexical_scores, load_corpus, ranked  # noqa: E402

CORPUS = RESEARCH / "retrieval_poc" / "heldout_corpus.json"


def jobs() -> list[dict]:
    return load_corpus(CORPUS)["jobs"]


def _fixture_response(payload: dict) -> dict:
    """Quote the submitted evidence in rank order, without inventing a job title."""
    first, *others = json.loads(payload["input"][0]["content"])["records"]
    draft = {
        "headline": f"Selected {first['category']}",
        "headline_source_ids": [first["id"]],
        "summary": first["text"],
        "summary_source_ids": [first["id"]],
        "highlights": [
            {"text": record["text"], "source_ids": [record["id"]]} for record in others
        ],
    }
    content = {"type": "output_text", "text": json.dumps(draft)}
    return {"status": "completed", "output": [{"type": "message", "content": [content]}]}


def select_records(records: list[dict], job: dict, exact_only: bool) -> list[dict]:
    """Optionally trim the existing top three without backfilling or using labels."""
    query = {"query": job["query"], "required_skills": job["required_skills"]}
    selected = ranked(lexical_scores(records, query), limit=3)
    by_id = {record["id"]: record for record in records}
    required = {skill.casefold() for skill in job["required_skills"]}
    return [
        by_id[key] for key in selected
        if not exact_only or not required
        or any(skill.casefold() in required for skill in by_id[key]["skills"])
    ]


def run_job(job_id: str, *, exact_only: bool = False) -> dict:
    corpus = load_corpus(CORPUS)
    job = next((item for item in corpus["jobs"] if item["id"] == job_id), None)
    if job is None:
        raise ValueError("Unknown fictional job ID.")

    selected = select_records(corpus["records"], job, exact_only)
    skills = {skill.casefold() for record in selected for skill in record["skills"]}
    missing = [skill for skill in job["required_skills"] if skill.casefold() not in skills]
    if not selected:
        return {"job": job, "records": [], "missing_skills": missing, "draft": None}

    records = [
        {"id": record["id"], "category": record["type"], "text": record["text"]}
        for record in selected
    ]
    # Exercise the backend contract without reading provider configuration.
    request = validate_request({"job_description": job["query"], "records": records})
    response = _fixture_response(provider_payload(request, "offline-fixture"))
    draft = extract_output(response, {record["id"] for record in records})
    return {"job": job, "records": request["records"], "missing_skills": missing, "draft": draft}
