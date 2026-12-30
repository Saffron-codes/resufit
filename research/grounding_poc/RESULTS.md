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
