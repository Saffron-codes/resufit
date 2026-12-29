# ResuFit functional requirements — draft 1

**Status:** Accepted as the stage 3 baseline. The questions at the end remain open and are not implied decisions. This document turns the accepted rough navigation flow into observable behavior. It does not select libraries, models, providers, storage schemas, or final UI details. The [project context](../PROJECT_CONTEXT.md) remains the source for scope and constraints; the [HTML flow](../design/index.html) shows the proposed routes.

## Core release boundary

The first functional slice covers onboarding from a master resume, verification and local retention of career facts, job description input, retrieval of relevant facts, grounded resume generation, human review, PDF export, and local saving of the resulting resume with its job description. Account sign-in is not required for onboarding or local profile use. History browsing, profile editing after onboarding, conversational refinement, and versioning remain later work.

## Onboarding and career profile

| ID | Requirement | Acceptance condition |
| --- | --- | --- |
| FR-01 | On a launch without a verified profile, start onboarding. On a returning launch with one, open Home. | A completed profile survives app restart; an incomplete onboarding state does not appear as a verified profile. |
| FR-02 | Allow selection of a master resume from device storage. | The app accepts a supported document or gives a clear reason it cannot use the selected file. Supported formats and limits will be decided after parsing research. |
| FR-03 | Extract candidate personal details, experience, skills, projects, achievements, education, and certifications from the selected resume. | Each category can be shown for review; missing or uncertain information remains visibly incomplete rather than being invented. |
| FR-04 | Let the person review and correct candidate records before they are trusted. | Each category can be inspected and corrected. The app does not treat unreviewed extracted content as verified. |
| FR-05 | Save the verified career profile on the device and make its records available to retrieval. | After save and restart, the verified records remain available. Generation cannot begin until the profile is ready. |

## Job input and generation

| ID | Requirement | Acceptance condition |
| --- | --- | --- |
| FR-06 | Accept pasted job description text or a job listing URL. | Empty input cannot proceed. For a URL, the user can inspect or correct the resulting description before generation if extraction is incomplete or inaccurate. |
| FR-07 | Identify job requirements from the description. | The generation flow uses identifiable requirements from the entered job description; it does not infer a role from unrelated data. |
| FR-08 | Retrieve relevant verified career records for the job. | Generation uses career information selected from the saved profile. The retrieval method and ranking are research decisions. |
| FR-09 | Generate a tailored resume using the retrieved facts. | The draft reflects the job requirements and contains no invented skills, roles, dates, durations, achievements, or metrics. If there is not enough support for a claim, omit or flag it. |
| FR-10 | Check generated claims against the verified profile and expose source information where feasible. | Unsupported claims cannot silently become final resume content. The reviewer can identify which career records support important claims. The exact review presentation remains open. |
| FR-11 | Show processing state and recover from failure. | A person can tell when generation is in progress. Invalid input, extraction failure, provider unavailability, interruption, and generation failure give an understandable recovery path without unnecessarily losing entered job text. |
| FR-15 | Allow an optional AI connection to be configured when generation needs it. | Resume upload and profile verification work without Google sign-in or an AI credential. Generation checks for an available provider and gives a clear setup or recovery path if none is configured. The initial proof will investigate a user-supplied OpenAI API key; the distributed-app credential design remains unresolved. |

## Review and output

| ID | Requirement | Acceptance condition |
| --- | --- | --- |
| FR-12 | Show the generated resume for human review and correction. | The person can inspect the complete draft and change its wording before finalizing it. Edits remain subject to factual grounding. |
| FR-13 | Save a finalized resume locally with the job description used to produce it. | An explicit save action stores the final resume and its associated description on the device. No automatic draft retention is assumed for this first slice. |
| FR-14 | Export the reviewed resume as a PDF. | The exported PDF contains the reviewed content. An export failure leaves the reviewed content available for retry. |
| FR-16 | Retain a revisable source for the generated PDF. | Updating the resume's source and rendering again produces a new PDF without treating the previous PDF as the editable source. LaTeX `.tex` is the preferred format, subject to a viable native Android compilation proof. |

## Product constraints that apply to every requirement

- Career data and saved resumes are local-first; no remote database is part of the plan.
- Do not transmit more personal data to any cloud AI operation than that operation needs. Clearly handle unavailable connectivity or provider access when cloud inference is required.
- Do not hardcode credentials or use unofficial ChatGPT authentication mechanisms. A user-supplied API key is the first provider proof; official Sign in with ChatGPT is secondary and remains unverified on Android. Neither is yet an approved production credential design.
- Use fictional data in tests, examples, and public screenshots. Never commit a real resume or personal career profile.
- Avoid silently losing in-progress user input when an operation fails or the app is interrupted. The exact persistence policy needs design and testing.
- Accessibility, lifecycle behavior, errors, performance, and secure local handling are quality requirements to specify in more detail during architecture and testing.

## Deferred functionality

Saved-resume browsing and reopening, post-onboarding profile editing and re-indexing, natural-language refinement, conversational RAG, conversation history, and resume versioning are outside the first functional slice. Saving the resume and its job description is in scope now so these features can be added later.

## Open behavior choices

1. **Document input:** Which resume formats should the first slice support? PDF only is the smallest target; DOCX could follow if the parsing proof of concept supports it reliably.
2. **Job URL:** If a listing cannot be extracted, should the app return to the same screen and ask for pasted text? This is the proposed recovery path.
3. **Verification:** Does every extracted category need an explicit reviewed state before the profile can be saved, including empty categories? This draft assumes yes.
4. **Review editing:** Should the first slice allow direct editing of resume text or editing structured sections? The HTML page suggests text editing; neither behavior is finalized.
5. **Saving and PDF:** Should save and export be separate actions? This draft treats them as separate capabilities, with explicit save before or alongside export; the rough screen currently combines the buttons.
6. **AI credential:** Can a user-supplied API key be acceptable only for a personal proof of concept, or should a distributed app require an official delegated sign-in, local inference, or a justified backend? [OpenAI advises against deploying keys in mobile clients](https://help.openai.com/en/articles/5112595-best-practices-for-api-key-safety).

Stage 4 can investigate these choices through focused proofs of concept. Final behavior should be agreed before implementation.
