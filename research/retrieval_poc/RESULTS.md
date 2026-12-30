# Fictional retrieval results

**Run date:** 30 December 2026. The [corpus](corpus.json) contains 14 fictional verified records, 5 fictional jobs, and 10 hand-labeled relevant record/job pairs. One job requests Kubernetes and Terraform, which appear in no record. These labels and method rules were created together; this is a sanity check, not a held-out accuracy benchmark.

## Retrieval comparison

Default context budget: 650 characters. Ranked methods return at most 3 records per job. `Irrelevant selected` counts records outside the hand labels; for full-context rows these are extra records exposed to the generator, not generated false claims. Host ranking times are tiny single-process Python observations and are not comparable to Android embedding inference times.

| Method | Relevant records found | Irrelevant selected | Supported exact skills present in selected records |
| --- | ---: | ---: | ---: |
| Full context, 650 characters | 5/10 | 20 | 12/16 |
| Full context, all 1,637 characters | 10/10 | 60 | 16/16 |
| Exact skills + keywords | 8/10 | 4 | 16/16 |
| On-device same-head embedding similarity | 8/10 | 7 | 15/16 |
| Hybrid rank fusion | 8/10 | 4 | 16/16 |

The embedding method retrieved `R14`, a paraphrased accessibility record that lexical ranking missed, but missed an exact-security record selected by lexical ranking and returned three unrelated records for the unsupported Kubernetes/Terraform job. Hybrid ranking did not improve total recall at this top-3 budget. The lexical and hybrid methods returned no records for the unsupported job. Missing `R13` shows that an offline mobile achievement expressed without the job's exact terms is still hard to retrieve.

## Device and package observations

The isolated MediaPipe proof ran on a connected API 37 phone with no internet permission. A single run initialized the model in 133 ms, embedded 14 records in 484 ms, and embedded 5 job queries in 96 ms. It produced 100-dimensional vectors. The observed Java heap before/after delta was about 1,852 KiB; this is **not** peak process memory. The standalone universal debug APK was about 144 MiB, including multiple native ABIs, the 6.1 MB model, the dependency, and the fictional corpus. It is not an incremental size estimate for an ABI-split production app.

The packaged MediaPipe task exposed only `response_encoding`; the query head listed in model metadata was unavailable through this task. The reported embedding comparison therefore uses the same response head for both sides. A true query/document embedding configuration or another model must be tested before drawing conclusions about semantic retrieval quality.

## Decision status

No vector index or embedding library is selected. The tiny full-context case fits in 1,637 characters, so sending all verified records remains a plausible simple option when privacy and model context allow it. Structured exact matching gives a strong baseline for named skills and can abstain on unsupported requirements. A larger held-out fictional corpus, a suitable query/document model, repeated device measurements, and explicit grounding checks are needed before deciding whether an embedding index adds enough value.
