# ResuFit rough screens and navigation

Open [index.html](index.html) locally to review the route map, then follow its links to each independent screen mockup. The pages use fictional data and share [styles.css](styles.css). No build or server is required; the mockups do not change the Android app.

The rough navigation flow was accepted for the next stage. These pages are not final UI or a working application. Links simulate route transitions. Uploading, extraction, AI generation, editing, saving, and PDF export are illustrative only.

The next-stage behavior draft is in [functional requirements](../docs/FUNCTIONAL_REQUIREMENTS.md).

Updated research direction: onboarding still starts with resume upload and needs no Google sign-in. AI configuration is optional until generation needs it. A user-supplied OpenAI API key is the first proof-of-concept path; Sign in with ChatGPT is secondary. A conditional AI-setup route is not designed yet because its credential handling is under research. LaTeX is proposed for revising generated output, while uploaded master resumes still need separate ingestion.

## Proposed core routes

| Route | Screen | Primary next route |
| --- | --- | --- |
| First launch without a saved profile | `01-onboarding.html` | `02-profile-review.html` |
| Extracted profile review | `02-profile-review.html` | `03-home.html` |
| Returning launch | `03-home.html` | `04-job-description.html` |
| Job description entry | `04-job-description.html` | `05-generating.html` |
| Generation progress | `05-generating.html` | `06-resume-review.html` |
| Generated resume review | `06-resume-review.html` | `03-home.html` after save/export |

`07-history.html` is an optional secondary route from Home for reopening saved work. It is included to test the navigation shape, not to move history ahead of the core flow.

## Working navigation choices

1. Use one grouped profile review page, with category details available for correction.
2. Do not add a separate job-requirement confirmation page in the initial flow.
3. Ask for an explicit save after resume review; automatic drafts are not assumed.
4. Defer History navigation until the core flow works.

Invalid files, extraction errors, unavailable AI, interrupted generation, and failed export need dedicated error states later. The current route map shows where they return, without inventing detailed recovery UI yet.
