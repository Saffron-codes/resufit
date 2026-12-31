# Codex Cloud handoff: finish Stage 4, then plan the next stages

**Status:** Working plan, not an architecture decision. Continue on
`research/stage4-grounding-evaluation`; never merge or push to `master` as part
of this handoff. Read `AGENTS.md`, `PROJECT_CONTEXT.md`,
`docs/FUNCTIONAL_REQUIREMENTS.md`, and `docs/TECHNICAL_RESEARCH_PLAN.md` before
changing code. The latest physical-phone evidence is in
[Stage 4 phone results](evidence/stage4-phone/README.md). Use only fictional
career data and documents. Do not use live AI calls or provider credentials.

## Immediate Stage 4 tasks, in order

1. **Close device and accessibility gaps.** Traverse the debug review with an
   actual screen reader: generate, inspect citations, change a source, approve,
   edit and reapprove, and export. Record spoken labels, order, and any blocked
   control. Inspect a manually exported multi-page fictional PDF in a viewer,
   including page boundaries and selectable text. Fix reproducible defects and
   preserve screenshots or concise test notes without personal phone content.
2. **Exercise document and lifecycle failures.** Use a test document provider
   or a focused instrumented failure harness to reject or interrupt an export.
   Verify that the app retains the reviewed draft and offers retry. Test picker
   cancellation, an unreadable local PDF, activity recreation, and process
   death separately; record the current loss or retention behavior. Process
   death persistence is a later product decision, not an implied Stage 4 fix.
   Compare local import with additional fictional layouts and another provider
   where available. Never browse or capture a user's real documents.
3. **Complete focused research comparisons.** Run the held-out fictional
   retrieval corpus with a matching query/document embedding path if feasible;
   report any tool or model limitation rather than treating same-head vectors
   as that comparison. Expand unsupported headline and summary grounding cases
   and report measured false accepts and false rejects. Do not select a
   production retriever or grounding rule from these small authored corpora.
4. **Close Stage 4 with evidence.** Update the technical research plan with
   results, explicit failures and unverified checks, plus recommendations for
   Stage 5. Run relevant host, Android unit, and device tests for code changes,
   `assembleDebug`, `assembleRelease`, release-manifest inspection, and
   `git diff --check`. If Codex Cloud has no Android device, run what it can and
   leave device-only checks clearly assigned to the local host.

Stage 4 is ready for a technology-selection proposal when the core fictional
generate → cite → review → export flow remains green, the above checks are
reported, and remaining limits are explicit. A failed experiment can close as
documented evidence; it does not require adding a production dependency.

## Stage 5: technology-selection decision gate

Prepare a short options memo with measured evidence, costs, compatibility, and
one recommendation for each decision below. Obtain owner direction before
implementing significant selections:

- Supported first-slice document formats and on-device extraction path,
  including API 24–34 behavior, scans/OCR, error handling, and whether PDF-only
  is the first release boundary.
- Local profile and saved-resume persistence; lifecycle recovery policy for
  unfinished review; and how verified records stay distinct from extracted
  candidates. No remote profile database.
- Retrieval approach and grounding checks, using source IDs, exact-skill
  handling, held-out results, performance, and APK impact. Human approval
  remains required.
- Production backend access and cost controls before any public distribution.
  The current loopback debug server and debug-only cleartext setting are proof
  infrastructure, not a deployment design. Keep provider keys off Android.
- Native PDF capabilities and limits, including Unicode/text selection,
  accessibility, pagination, export retry, and retained editable source.

Record chosen and deferred options in the research plan only after direction.
Do not treat the current proof code, candidate libraries, or open functional
choices as settled technology decisions.

## Stages 6–12 after the Stage 5 decisions

| Stage | Deliverable and exit check |
| --- | --- |
| 6. Data modeling | Define verified career records, provenance, candidate extraction, job input, reviewed draft, and saved PDF metadata. Show how a claim links to verified source IDs and how local migration will work; review the model before storage code. |
| 7. System architecture | Describe native Android data flow, local storage, retrieval, AI backend boundary, lifecycle recovery, and error handling. Include security and performance budgets; approve major module and dependency choices before implementation. |
| 8. UI design | Turn the approved flow into accessible Android screens for onboarding, verification, job input, review, and export. Validate keyboard, large text, dark mode, and screen-reader behavior with fictional content. |
| 9. Development backlog | Break the first functional slice into independently testable increments with acceptance criteria mapped to the functional requirements. Sequence local verification before cloud generation and PDF export. |
| 10. Feature implementation | Build those increments with tests and fictional fixtures. Keep the reviewable structured draft as the editable source of exported PDFs; preserve explicit approval of grounded claims. |
| 11. Testing and performance | Exercise supported Android versions, process death, provider failures, retrieval quality, PDF output, accessibility, security, and memory/latency budgets on representative devices. |
| 12. Documentation and release | Document setup, limits, privacy and backend operation; verify release manifests and credential handling. Public distribution needs an approved authentication, HTTPS, abuse, and spending-control design. |

These are gates, not permission to skip stages or finalize architecture in a
single cloud run. The Stage 3 [functional requirements](FUNCTIONAL_REQUIREMENTS.md)
remain the acceptance baseline; its open behavior choices need explicit
resolution before the relevant production behavior is implemented.

## Codex Cloud execution notes

Start each run by fetching the development branch and checking the current
commit and working tree. Preserve unrelated work; do not commit generated build
directories. Cloud runs can inspect code, run host tests, build Android with an
available SDK, and produce reviewable docs and patches. USB phone tests,
screen-reader audio observations, and local document-provider interaction may
require the owner's connected-device host. Never claim those checks passed
from an emulator or host-only test. For every increment, report passed,
failed, and unverified checks, then commit and push verified changes only to
the development branch.
