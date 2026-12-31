# Offline draft review · Stage 4

From the repository root with the existing backend requirements available, list the
ten fictional jobs, then start a review.

```sh
python3 research/review_poc/demo.py
python3 research/review_poc/demo.py K01
```

Use fictional edits only. Compare each line with its cited evidence and with the
job. For K01, the last highlight concerns maps, unrelated to inventory. Try these
commands one at a time, checking the displayed evidence before each approval.

```text
remove 4
edit 1 H01 Kotlin inventory app
edit 2 H01 Built an offline Android inventory app with Jetpack Compose and Room.
approve 1
approve 2
approve 3
finish
```

Use comma-separated IDs for multiple sources. Editing either text or citations
resets approval for that claim. Removing a highlight renumbers later claims.
Try adding “Senior” to the headline to trigger an advisory warning. Correct it
before finishing. An empty warning list cannot establish factual support.

Only finished JSON goes to standard output. Prompts and evidence go to standard
error. Nothing is saved automatically. Exit status 1 means no draft was emitted
(no evidence, quit, or interrupted input). Invalid arguments return 2.

## What runs

The existing lexical ranker selects up to three records. The proof passes only
their IDs, categories and text with the job description through backend request
validation and payload construction. An offline fixture quotes the first record
as the summary and remaining records as highlights. The headline names the first
record category. The actual backend response parser checks citations against the
submitted IDs. Review uses the unchanged grounding warnings. No HTTP server,
provider configuration, Android app, persistence or PDF renderer is involved.

The missing-skill notice compares structured tags before drafting. Those tags
may contain information absent from the cited text. Check the text itself.
For K08 the default returns a C record even though the job requires Rust.
Use `quit` to discard it, then try `python3 research/review_poc/demo.py K08 --exact-only`.
K09 has no candidates in either mode.

## Reproduce the comparison

```sh
cd research/review_poc
python3 -m unittest -v
python3 compare.py
```

The optional filter retains a top-three candidate only when it shares at least
one case-insensitive skill tag with the job, preserving punctuation such as C++.
It leaves jobs without required skills unchanged and never backfills. Labels are
used for scoring after selection only.

| Fictional jobs | Mode | Relevant pairs found | Outside labels | Nonempty selections |
| --- | --- | ---: | ---: | ---: |
| Original 5 | Default | 8/10 | 4 | 4 |
| Original 5 | Filtered | 8/10 | 4 | 4 |
| Second 10 | Default | 11/13 | 10 | 9 |
| Second 10 | Filtered | 11/13 | 5 | 8 |

Filtering removed K01/H05, K03/H15 and H21, K05/H17 and K08/H13.
Shared tags still admitted K02/H01 and H06, K04/H11, K05/H12 and K06/H01.
Both modes missed J01/R13, J02/R14, K01/H22 and K02/H21. Trimming cannot
recover missing candidates. Exact tags may exclude a valid paraphrase.

These are project-authored labels already inspected during development.
The results measure evidence selection, not human review or AI quality.
Keep both modes experimental. Test unseen paraphrases and incomplete skill
tags before considering a default change.
