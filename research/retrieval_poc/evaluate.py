"""Deterministic host evaluation of fictional, verified career records.

The optional vectors file is generated on an Android device by the isolated proof.
This script never sends records or job descriptions to a service.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STOP_WORDS = set("a an and as by for in of on or the to with from using build built role app".split())


def tokens(value: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", value.casefold())) - STOP_WORDS


def canonical_skill(value: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", value.casefold()))


def load_corpus(path: Path) -> dict:
    corpus = json.loads(path.read_text())
    record_ids = [r["id"] for r in corpus["records"]]
    job_ids = [j["id"] for j in corpus["jobs"]]
    if len(set(record_ids)) != len(record_ids) or len(set(job_ids)) != len(job_ids):
        raise ValueError("duplicate record or job ID")
    if any(set(j["relevant_ids"]) - set(record_ids) for j in corpus["jobs"]):
        raise ValueError("job relevance label references a missing record")
    if any(not r["id"] or not r["text"] or not r["skills"] for r in corpus["records"]):
        raise ValueError("records require an ID, text, and skills")
    return corpus


def full_context(records: list[dict], budget_chars: int) -> list[str]:
    """Original record order; no relevance model. A real prompt has additional overhead."""
    selected, used = [], 0
    for record in records:
        size = len(record["id"]) + len(record["text"]) + len(", ".join(record["skills"])) + 4
        if used + size > budget_chars:
            break
        selected.append(record["id"])
        used += size
    return selected


def lexical_scores(records: list[dict], job: dict) -> dict[str, float]:
    query_words = tokens(job["query"])
    required = {canonical_skill(s) for s in job["required_skills"]}
    scores = {}
    for record in records:
        record_words = tokens(record["text"] + " " + " ".join(record["skills"]))
        exact = required & {canonical_skill(s) for s in record["skills"]}
        # Structured exact skills matter more than common words. No substring matching.
        scores[record["id"]] = 3.0 * len(exact) + len(query_words & record_words) / max(1, len(query_words))
    return scores


def ranked(scores: dict[str, float], limit: int, positive_only: bool = True) -> list[str]:
    return [record_id for record_id, score in sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))
            if not positive_only or score > 0][:limit]


def cosine(left: list[float], right: list[float]) -> float:
    if len(left) != len(right) or not left:
        raise ValueError("embedding dimensions differ or are empty")
    denominator = math.sqrt(sum(x * x for x in left) * sum(x * x for x in right))
    if denominator == 0:
        raise ValueError("zero-length embedding")
    return sum(x * y for x, y in zip(left, right)) / denominator


def load_vectors(path: Path, corpus: dict) -> dict:
    data = json.loads(path.read_text())
    if set(data["records"]) != {r["id"] for r in corpus["records"]}:
        raise ValueError("vector record IDs do not match corpus")
    if set(data["jobs"]) != {j["id"] for j in corpus["jobs"]}:
        raise ValueError("vector job IDs do not match corpus")
    vectors = list(data["records"].values()) + list(data["jobs"].values())
    widths = {len(vector) for vector in vectors}
    if len(widths) != 1 or 0 in widths or not all(math.isfinite(x) for v in vectors for x in v):
        raise ValueError("vectors require one finite, nonempty dimension")
    return data


def evaluate(corpus: dict, budget_chars: int, top_k: int, vectors: dict | None = None) -> dict:
    records = corpus["records"]
    context = full_context(records, budget_chars)
    all_skills = {canonical_skill(skill) for record in records for skill in record["skills"]}
    methods: dict[str, dict[str, list[str]]] = {"full_context_budgeted": {}, "full_context_all": {}, "lexical": {}}
    if vectors is not None:
        methods.update({"embedding": {}, "hybrid": {}})
    elapsed_ns: dict[str, list[int]] = {name: [] for name in methods}
    for job in corpus["jobs"]:
        job_id = job["id"]
        methods["full_context_budgeted"][job_id] = context
        methods["full_context_all"][job_id] = [record["id"] for record in records]
        start = time.perf_counter_ns()
        lexical = lexical_scores(records, job)
        lexical_rank = ranked(lexical, top_k)
        elapsed_ns["lexical"].append(time.perf_counter_ns() - start)
        methods["lexical"][job_id] = lexical_rank
        if vectors is not None:
            start = time.perf_counter_ns()
            similarity = {record["id"]: cosine(vectors["jobs"][job_id], vectors["records"][record["id"]])
                          for record in records}
            semantic_rank = ranked(similarity, top_k, positive_only=False)
            elapsed_ns["embedding"].append(time.perf_counter_ns() - start)
            methods["embedding"][job_id] = semantic_rank
            start = time.perf_counter_ns()
            # Rank fusion keeps exact structured skills visible. A lexical empty result abstains.
            if lexical_rank:
                lex_all = ranked(lexical, len(records))
                sem_all = ranked(similarity, len(records), positive_only=False)
                fused = {record["id"]: (1 / (10 + lex_all.index(record["id"]) + 1) if record["id"] in lex_all else 0)
                         + 1 / (10 + sem_all.index(record["id"]) + 1)
                         + 0.02 * len({canonical_skill(s) for s in record["skills"]}
                                      & {canonical_skill(s) for s in job["required_skills"]})
                         for record in records}
                methods["hybrid"][job_id] = ranked(fused, top_k, positive_only=False)
            else:
                methods["hybrid"][job_id] = []
            elapsed_ns["hybrid"].append(time.perf_counter_ns() - start)

    rows = []
    for method, selections in methods.items():
        relevant_total = found_total = false_total = supported_skill_total = selected_skill_total = 0
        for job in corpus["jobs"]:
            relevant = set(job["relevant_ids"])
            selected = set(selections[job["id"]])
            relevant_total += len(relevant)
            found_total += len(relevant & selected)
            false_total += len(selected - relevant)
            required = {canonical_skill(s) for s in job["required_skills"]} & all_skills
            selected_skills = {canonical_skill(skill) for record in records if record["id"] in selected
                               for skill in record["skills"]}
            supported_skill_total += len(required)
            selected_skill_total += len(required & selected_skills)
        rows.append({"method": method, "recall": f"{found_total}/{relevant_total}",
                     "irrelevant_selected": false_total,
                     "supported_skill_coverage": f"{selected_skill_total}/{supported_skill_total}",
                     "mean_rank_ms": round(sum(elapsed_ns[method]) / max(1, len(elapsed_ns[method])) / 1e6, 4),
                     "selected": selections})
    return {"budget_chars": budget_chars, "top_k": top_k,
            "all_context_chars": sum(len(r["text"]) + len(", ".join(r["skills"])) + len(r["id"]) + 4 for r in records),
            "unsupported_required_skills": {job["id"]: [s for s in job["required_skills"] if canonical_skill(s) not in all_skills]
                                            for job in corpus["jobs"]}, "methods": rows}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, default=HERE / "corpus.json",
                        help="Fictional corpus JSON (default: original sanity corpus)")
    parser.add_argument("--vectors", type=Path, help="JSON exported by the isolated Android embedding proof")
    parser.add_argument("--budget-chars", type=int, default=650)
    parser.add_argument("--top-k", type=int, default=3)
    args = parser.parse_args()
    if args.budget_chars <= 0 or args.top_k <= 0:
        parser.error("budget and top-k must be positive")
    corpus = load_corpus(args.corpus)
    vectors = load_vectors(args.vectors, corpus) if args.vectors else None
    print(json.dumps(evaluate(corpus, args.budget_chars, args.top_k, vectors), indent=2))


if __name__ == "__main__":
    main()
