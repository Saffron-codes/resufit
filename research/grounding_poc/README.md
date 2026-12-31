# Fictional grounding proof

This isolated Stage 4 host check measures what the backend's current source-ID validation establishes. It uses only hand-written fictional records and drafts in [cases.json](cases.json) and a separate [evaluation set](evaluation.json). It makes no AI request, stores no profile, and does not change backend behavior.

From this directory, after installing the backend's `requirements.txt` in a virtual environment:

```sh
python -m unittest -v test_evaluate.py test_evaluation.py test_headline_summary.py
python evaluate.py
python evaluate.py --fixture evaluation.json
python evaluate.py --fixture headline_summary.json
```

The first comparator calls the real `backend.extract_output` function, which checks response structure and whether headline, summary, and highlight source IDs were supplied. The second adds a deliberately strict rule: a highlight must occur verbatim within at least one cited record. A third emits experimental warnings when a number, named skill, or seniority term in a claim is absent from its cited evidence. Neither comparator is a proposed validator.

Each case has a manually assigned support label. The suite includes a missing skill, invented metric, conflicting date, wrong and unknown citations, unsupported summary and headline, a supported paraphrase, a supported alias that triggers a false warning, and an unsupported unanchored claim that escapes the warning rule. The warning vocabulary is deliberately small and hand-written for this fixture.

`headline_summary.json` adds a focused, project-authored comparison for headline
and summary support. The measured results and limitations are in
[RESULTS.md](RESULTS.md#headline-and-summary-stress-cases).

See [RESULTS.md](RESULTS.md) for the outcomes and limits. No automated check here proves factual grounding; human review remains necessary.
