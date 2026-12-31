# Grounding sanity-check results

**Run date:** 30 December 2026. Eleven fixed fictional drafts against three fictional career records. Labels were authored with the cases, so these counts are diagnostic examples, not accuracy estimates. The three tests and the offline evaluator passed.

| Check | Unsupported drafts rejected | Supported drafts accepted |
| --- | ---: | ---: |
| Current backend structure and source-ID check | 1/8 | 3/3 |
| Strict cited-highlight text containment | 6/8 | 1/3 |
| Experimental number, skill, and seniority warnings | 7/8 | 2/3 |

The current backend rejected only an unknown source ID. It requires IDs for headline, summary, and highlights, but accepted a valid ID attached to an unrelated claim, a missing skill, a changed year, an invented percentage, and unsupported headline and summary text. This confirms that an existing citation ID is not evidence that its record supports the statement.

Verbatim highlight containment flagged the missing skill, metric, date, wrong citation, unknown citation, and an unsupported claim without obvious anchors. It also rejected two supported rewrites. Because that rule examines highlights only, it still accepted the unsupported headline and summary. Requiring full-text quotation throughout a resume would obstruct normal rewriting and would not solve semantic support.

The experimental warning rule flagged a changed year, invented percentage, unsupported skill, mismatched citation, unsupported summary count, and unsupported seniority headline. It missed an unsupported claim with no numeric, skill, or seniority anchor. It also warned on a supported Android/TalkBack wording variant because its tiny literal skill vocabulary does not understand aliases. Headline, summary, and highlights were compared with their cited records; this makes the evidence scope explicit but still cannot establish semantic support.

**Recommendation:** Keep headline, summary, and each highlight traceable to source records in the proof. Numeric/date and structured-skill mismatches can be useful warning signals, but should not auto-approve or auto-reject a draft. Compare candidate warnings with independent human labels and paraphrase cases before deciding on a rule. This run did not test prompt compliance, a live provider, real career records, or human review effectiveness. No production grounding rule is selected.

## Separate fictional evaluation

The [second fixture](evaluation.json) uses three new records and 15 hand-labeled drafts.
Each unsupported draft isolates one problem. Support requires evidence in the cited
records, even if the claim appears elsewhere. All three checks ran unchanged.
These project-authored cases cannot estimate performance on real drafts.

The ID check rejected 1/12 unsupported drafts and accepted 3/3 supported drafts.
Containment rejected 8/12 and accepted 1/3. Anchors warned on 6/12 unsupported
drafts and left 2/3 supported drafts clear. A false positive (FP) flags a supported
draft. A miss leaves an unsupported draft clear. OK means agreement with the label.

| Case | Label and reason | IDs | Containment | Anchors |
| --- | --- | --- | --- | --- |
| rewrite | Supported recovery documentation paraphrase | OK | FP | OK |
| fraction | Supported because 1/4 equals 25%, but parsed as 1 and 4 | OK | FP | FP |
| combined | Supported summary draws separate facts from E1 and E3 | OK | OK | OK |
| wrong_skill_source | Python reports appear only in E1, cited E3 | Miss | OK | OK |
| wrong_task_source | Export testing appears only in E3, cited E1 | Miss | OK | Miss |
| changed_year | 2020 replaces 2019 | Miss | OK | OK |
| swapped_year | 2022 was the end year | Miss | OK | Miss |
| changed_metric | Storage savings raised from 10% to 30% | Miss | OK | OK |
| swapped_metric | 25% belongs to latency, not storage | Miss | OK | Miss |
| inflated_title | Principal rank invented in headline | Miss | Miss | OK |
| new_role | Product Manager role invented in headline | Miss | Miss | Miss |
| team_size | Summary invents six reports | Miss | Miss | OK |
| misattribution | Summary links Python to cost savings without evidence across E1 and E2 | Miss | Miss | Miss |
| ownership | Testing exports does not establish roadmap ownership | Miss | OK | Miss |
| unknown_id | E9 absent despite accurate text | OK | OK | OK |

Containment ignores headline and summary wording. Anchor presence cannot tell which
event a year describes, which outcome a percentage measures, or whether a tool caused
an outcome. Keep human review and seek independent labels before changing warnings.

## Headline and summary stress cases

An [additional fixture](headline_summary.json) isolates headline and summary
claims while retaining one supported highlight. It contains 3 supported and 8
unsupported fictional drafts with valid source IDs. The existing comparators
were run unchanged; no provider request or model generation was involved.

| Check | Unsupported drafts rejected | Supported drafts accepted |
| --- | ---: | ---: |
| Backend structure and source IDs | 0/8 | 3/3 |
| Strict highlight-only containment | 0/8 | 3/3 |
| Experimental number, skill, and seniority warnings | 3/8 | 3/3 |

The warnings found an invented seniority rank in the headline, a summary whose
Python skill was absent from its cited record, and a changed percentage. They
missed a valid but wrong headline citation, an invented role, unsupported
roadmap ownership, a causal link assembled from separate records, and a start
year confused with an end year. A supported paraphrase and a supported summary
drawing on two records remained clear. The highlight-only rule accepted every
case because the unchanged highlight was supported; it says nothing about the
headline or summary.

These hand-authored labels characterize failure modes, not detection rates on
real drafts. Retain explicit source review for every claim. Do not use the
warning rule to automatically approve or reject content. Independent labels,
more paraphrases, and actual provider outputs are still needed before choosing
a grounding approach.
