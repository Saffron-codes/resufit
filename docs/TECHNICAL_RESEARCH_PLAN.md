# ResuFit technical research and proof-of-concept plan

**Status:** Stage 4 in progress. Research snapshot: 30 December 2026. The hybrid direction was subsequently approved: local Android profile and saved resumes, with a small stateless backend in this repository for cloud AI. LaTeX work was stopped. Earlier experiments below remain historical evidence. Use fictional fixtures only.

## Entry and provider direction

Onboarding starts directly with master resume upload. Google sign-in is unnecessary for a local profile and is removed from the current plan. AI configuration is optional until an AI operation is requested.

The first provider experiment was direct OpenAI API access using a user-supplied key in a host-side harness. The hybrid direction now places the provider key in the backend. [OpenAI's key-safety guidance](https://help.openai.com/en/articles/5112595-best-practices-for-api-key-safety) says not to deploy API keys in mobile clients and not to share or commit them. Do not put a key in source, Gradle properties, a built APK, test fixtures, logs, or this conversation. A real key is not needed to build the test harness; the owner can enter a restricted test key locally when it is time for a live request.

**Minimal API proof:** With fictional input and a restricted test project, send one request to the supported API, handle success, invalid key, unavailable network, and rate or spending limits. The separate stateless backend now handles AI drafting and holds the provider key. Public backend authentication and cost controls are still required before distribution.

**Progress:** The isolated [host-side API harness](../research/api_poc/README.md) now passes an offline fixture and five checks for request contents, credential isolation, non-retry behavior, and sanitized errors. A live request and Android-specific credential handling remain untested. The host harness is an API-contract proof, not an app implementation.

Official Sign in with ChatGPT remains a **secondary** research path. The [open-source overview](https://developers.openai.com/siwc/token-sharing-open-source) describes plan usage and dynamic registration. The [Android guide](https://developers.openai.com/siwc/native-mobile) describes Chrome Custom Tabs and an HTTPS App Link but no dedicated Android SDK or sample. The [open-source sign-in guide](https://developers.openai.com/siwc/token-sharing-open-source/sign-in) describes a loopback callback. Their compatibility in a backend-free Android app is unproved. A later SIWC proof must complete an eligible inference request, not merely sign in. No unofficial ChatGPT endpoints are candidates.

## Master resume ingestion proof

The master resume is an uploaded document, separate from the generated draft. PDF output does not extract career facts from an arbitrary uploaded PDF. The Android [Storage Access Framework](https://developer.android.com/training/data-storage/shared/documents-files) can let a person select a document without broad storage permission. The platform [PdfRenderer.Page reference](https://developer.android.com/reference/android/graphics/pdf/PdfRenderer.Page) shows page rendering across older Android versions, while its text-content APIs are version-dependent; `minSdk 24` means a current framework API alone should not be assumed to cover text extraction on every supported device. [ML Kit text recognition](https://developers.google.com/ml-kit/vision/text-recognition/v2/android) is a possible on-device OCR experiment for scanned pages, with bundled versus downloaded-model trade-offs.

**Minimal proof:** Compare candidate on-device parsers on fictional one-column, two-column, and image-only PDFs, plus an invalid file. Measure extracted text fidelity, order, page coverage, latency, memory, APK impact, and error behavior on API 24 and a current API level. Keep OCR as a separate experiment. Decide PDF versus DOCX support from results, licensing, and maintenance costs, not from the mockup.

**Progress:** The [fictional PDF ingestion experiment](../research/ingestion_poc/RESULTS.md) ran PdfBox-Android on API 24, 33, and 35 emulators, plus a user-supplied API 37 run; the framework text API ran on API 35 and 37. It recovered embedded text but not two-column logical order; image-only PDFs yielded no text. A fictional PDF selected through the document picker was extracted from its content URI on an API 35 emulator. OCR, other document providers, physical-device performance, and broader fixtures remain open. No production parser has been chosen.

## Retrieval proof

Create a small labeled corpus of fictional structured career records and job descriptions. Compare: (1) sending all verified records as context when the corpus fits, (2) exact skill and keyword ranking, (3) on-device embeddings, and (4) a hybrid of exact and semantic matching. Keep record IDs through every result so generated claims can point back to their sources.

Measure relevant-record recall at a small context budget, exact skill-match handling, false matches, indexing time, query latency, memory, model size, and offline behavior on a representative device. The experiment should expose whether embeddings add meaningful value over a simpler baseline before a vector index is chosen.

**Progress:** The isolated [fictional retrieval experiment](../research/retrieval_poc/RESULTS.md) compared full context, structured skill and keyword ranking, on-device same-head embeddings, and hybrid rank fusion on 14 records and 5 jobs. The API 37 device run produced vectors without internet permission. At top 3, lexical, embedding, and hybrid methods each found 8 of 10 labeled relevant pairs; embeddings added no overall recall and the isolated APK was large. The corpus is too small and model mode too limited for a production choice; a query/document embedding test and larger held-out corpus remain open.

## PDF output

The LaTeX experiment was discontinued. Render the reviewed structured draft to PDF in the native Android app, then test pagination, text selection, Unicode, and export failure handling with fictional data.

## Grounding proof

- **Grounding:** With fictional records, test prompts and validation rules against missing skills, conflicting dates, invented metrics, and unsupported summaries. Compare the produced claims with source record IDs. Human review remains required even if automated checking performs well.

## Order and exit criteria

1. Complete a fictional end-to-end AI request through `backend/` and `android/`. Keep the provider key server-side.
2. Continue master resume ingestion and retrieval proofs as needed for the core flow. Use native Android PDF rendering.
3. Test grounding against the resulting structured draft and native PDF revision loop.
4. Defer SIWC unless the backend approach proves insufficient.
5. Keep the backend stateless and local-first data on Android. Before public deployment, design authentication, HTTPS, abuse controls, and spending limits; the local development server is not a production deployment.

The [open behavior choices](FUNCTIONAL_REQUIREMENTS.md#open-behavior-choices) can be resolved as evidence arrives. No credentials or personal resumes are needed for ingestion, retrieval, grounding, or native PDF experiments.
