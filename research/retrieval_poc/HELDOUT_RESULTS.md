# Separate fictional retrieval evaluation

**Run date:** 30 December 2026. The [evaluation-only corpus](heldout_corpus.json) has 24 fictional career records, 10 fictional jobs, and 13 hand-labeled relevant record/job pairs. The ranking and scoring rules in `evaluate.py` were unchanged. Labels were authored with this corpus and have not been independently reviewed, so this is a broader stress check, not a blind accuracy benchmark. All examples are fictional.

## Reproduce

From `research/retrieval_poc/`:

```sh
python3 -m unittest -v test_evaluate.py
python3 evaluate.py --corpus heldout_corpus.json
```

Defaults are a 650-character context budget and top 3 ranked records. The entire corpus uses 2,599 characters before prompt overhead. `Irrelevant selected` counts selected records outside the hand labels, including every extra record shown by full context. It does not measure generated false claims.

| Method | Relevant found | Irrelevant selected | Supported exact skills covered |
| --- | ---: | ---: | ---: |
| Full context, first 650 characters | 3/13 | 47 | 8/27 |
| Full context, all 2,599 characters | 13/13 | 227 | 27/27 |
| Structured exact skills + keywords, top 3 | 11/13 | 10 | 27/27 |

The 650-character full-context slice contains only H01–H05, which makes its score sensitive to record order. All-context exposure finds every labeled record but also exposes 227 irrelevant record/job pairs. The lexical method selects every *supported exact skill* somewhere among its top 3 results, while missing H21 for the Android accessibility job K02 and H22 for the offline Android job K01. Both records use related wording without the job's exact skill names.

| Job | Labeled relevant IDs | Lexical top 3 | Observation |
| --- | --- | --- | --- |
| K01 offline Android | H01, H02, H22 | H01, H02, H05 | H22 paraphrase missed; offline maps H05 was extra. |
| K02 Android accessibility | H03, H21 | H03, H06, H01 | H21 spoken-navigation paraphrase missed. |
| K03 accessible React web | H08 | H08, H21, H15 | H08 first; related design and React Native records were extra. |
| K04 Python data APIs and ETL | H09, H10 | H09, H10, H11 | Both labeled records found; dashboard record extra. |
| K05 embedded C firmware | H13 | H13, H12, H17 | Exact C record first; C++ firmware and a weak keyword match extra. |
| K06 Android QA and localization | H18, H19 | H18, H19, H01 | Both labeled records found; unrelated Android record extra. |
| K07 Kubernetes/Terraform | H20 | H20 | Exact supported record only. |
| K08 unsupported Rust/Linux | none | H13 | Generic “embedded” wording caused a false positive despite no supported required skill. |
| K09 unsupported Neo4j/Cypher | none | none | Correct abstention. |
| K10 iOS SwiftUI | H14 | H14 | Exact supported record only. |

At top 2, the lexical method still finds 11/13 labeled records with 4 extra selections; at top 5 it remains 11/13 with 17 extras. Increasing the result limit does not recover the two missed paraphrases in this corpus. This is a result of the frozen rules and labels, not a tuned threshold recommendation.

## Decision limit

No semantic or hybrid row is reported because the available on-device vector export contains IDs for the original corpus only. Reusing it would not evaluate these jobs and records. The existing MediaPipe proof also exposes only same-head embeddings, not its intended query/document heads. A matching new vector run and a more independent labeled corpus are required before comparing semantic or hybrid ranking or choosing a production retriever. The false positive on K08 shows that lexical abstention needs a stronger unsupported-skill rule; these measurements alone do not define it.

**31 December follow-up:** The five host tests and the held-out lexical baseline
passed again with the counts above. The isolated Android proof built offline
with the 24-record/10-job fictional corpus and the already cached model, but
two existing emulator AVDs exited during boot (code 139), before the app could
generate vectors. No held-out semantic or hybrid score was produced. Even a
successful run of this APK would measure same-head similarity only: its
MediaPipe task exposes `response_encoding` for both records and queries, not
the model's intended query/document head pair. A true dual-head comparison
needs a separately evaluated inference path; it is not implied by this build.
