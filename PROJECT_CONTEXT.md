# ResuFit — Project Context

## Purpose and scope

ResuFit is an open-source, local-first native Android application for generating resumes tailored to job descriptions through Retrieval-Augmented Generation (RAG). A person maintains a verified career knowledge base covering personal details, experience, skills, projects, achievements, education, and certifications. The project is an engineering portfolio, not a commercial SaaS product. Engineering depth takes priority over feature breadth.

The goals are to demonstrate modern Android development, a functional RAG pipeline, on-device embeddings and retrieval, factually grounded resume generation, local-first data management, and thoughtful architecture, testing, security, and performance work.

## Core user flows

### First-time onboarding

1. Upload a comprehensive master resume.
2. Extract structured career information and show it for verification and editing.
3. Save the verified information locally and prepare the career knowledge base for retrieval.
4. Enter the main application.

Returning users should keep their local profile and need not repeat onboarding.

### Resume generation

1. Enter a job description or job listing URL.
2. Extract and analyze its requirements.
3. Retrieve relevant verified career information.
4. Generate a grounded, tailored resume.
5. Review, correct, and refine it.
6. Export it as a PDF and save it locally with the associated job description.

## Planned secondary functionality

History of generated resumes and their original job descriptions, reopening previous resumes, profile editing and incremental re-indexing, resume versioning, and conversational RAG with natural-language refinements and conversation history are planned but should not block the core flow. Conversation context should include the original job description, generated resume, relevant career records, and prior messages.

## AI and RAG direction

Conceptual preparation pipeline: master resume → document parsing → structured career extraction → user verification → local storage → embedding generation → local indexing.

Conceptual generation pipeline: job description → requirement extraction → retrieval → context construction → LLM generation → factual validation → resume rendering.

Represent career information as meaningful structured records, not only arbitrary text chunks. Retrieval may combine semantic similarity, exact skill matching, keyword retrieval, experience relevance, and achievement relevance. Generated content must be grounded in verified records: never invent skills, achievements, employment history, experience duration, or metrics. Aim to trace statements back to their source records. Evaluate full-context prompting, vector retrieval, and hybrid retrieval during research rather than assuming one approach is best.

## Technical direction and constraints

Start from the existing Android project. Kotlin, Jetpack Compose, Material 3, Navigation, Coroutines and Flow, ViewModel, Room, DataStore, Hilt, WorkManager, Retrofit and OkHttp, Android Keystore-backed credential protection, Storage Access Framework, local embeddings and retrieval, and native PDF generation are candidates, not finalized selections. Evaluate libraries and approaches during technical research and proofs of concept; add no unnecessary dependencies or architectural complexity.

The host-side API proof used an optional, user-supplied OpenAI API key. The selected hybrid direction keeps the provider key in the small backend, never in the Android app. No Google sign-in is needed for the local career profile; onboarding begins with resume upload. Official Sign in with ChatGPT (SIWC) is a secondary research option, subject to validation of its availability, eligibility, Android compatibility, and requirements. Do not use unofficial authentication endpoints, reverse-engineered ChatGPT APIs, or browser session tokens. Keep the AI provider replaceable. Public backend client authentication remains unresolved. Local inference remains another option to evaluate.

LaTeX work has been discontinued. Generate a reviewable structured resume draft and render the reviewed content to PDF in the native Android app. The uploaded master resume is a separate input and still needs extraction and verification.

Use native Android, a local-first architecture, and no remote database. A small stateless backend in this Git repository is now approved for cloud AI requests and provider-key protection; it must not become a remote career-profile store. Local-first does not require every AI operation to work offline. Do not add monetization, customer analytics, commercial product features, hardcoded keys or credentials, or personal resume data to version control. Use fictional career data in tests and public demonstrations. If cloud inference is used, transmit only what the requested operation needs. Apache 2.0 is the proposed license, not yet a finalized repository change.

## Engineering principles

Keep concerns separated, state flow unidirectional and lifecycle aware, business logic testable, and abstractions and modules justified by need. Favor dependency inversion, secure credential handling, graceful errors, process-death and configuration-change handling, and performance-conscious implementation. Document important technical decisions.

## Development stages

1. Rough screen planning — completed.
2. Navigation and application flows — rough HTML flow approved.
3. Functional requirements — baseline accepted; unresolved behavior choices are tracked in the requirements draft.
4. Technical research and proofs of concept — in progress; hybrid direction approved, LaTeX work stopped.
5. Technology selection.
6. Data modeling.
7. System architecture.
8. UI design.
9. Development backlog.
10. Feature implementation.
11. Testing and performance benchmarking.
12. Documentation and release.

Proceed incrementally. Do not skip stages or independently finalize major architectural decisions. For significant decisions, explain approaches, trade-offs, and a recommendation before implementation, then obtain direction where needed.
