# ResuFit technical research and proof-of-concept plan

**Status:** Stage 4 in progress. Research snapshot: 30 December 2026. This plan gathers evidence and defines small experiments; it does not choose the production architecture or add dependencies to the Android app. Use fictional fixtures only.

## Entry and provider direction

Onboarding starts directly with master resume upload. Google sign-in is unnecessary for a local profile and is removed from the current plan. AI configuration is optional until an AI operation is requested.

The first provider experiment is direct OpenAI API access using a user-supplied key. This is a **personal proof-of-concept path**, not a decision to distribute a mobile app containing a key. [OpenAI's key-safety guidance](https://help.openai.com/en/articles/5112595-best-practices-for-api-key-safety) says not to deploy API keys in mobile clients and not to share or commit them. [Android Keystore](https://developer.android.com/privacy-and-security/keystore) protection could reduce at-rest exposure but cannot make a key used directly by a mobile client equivalent to a server-held secret. Do not put a key in source, Gradle properties, a built APK, test fixtures, logs, or this conversation. A real key is not needed to build the test harness; the owner can enter a restricted test key locally when it is time for a live request.

**Minimal API proof:** With fictional input and a restricted test project, send one request to the supported API, handle success, invalid key, unavailable network, and rate or spending limits, and inspect exactly what data leaves the device. Record whether a direct-key mobile client is acceptable only for personal development. Before any distributed release, compare an official delegated sign-in, on-device inference, or a justified minimal backend for credential protection. No production credential design is selected now.

**Progress:** The isolated [host-side API harness](../research/api_poc/README.md) now passes an offline fixture and five checks for request contents, credential isolation, non-retry behavior, and sanitized errors. A live request and Android-specific credential handling remain untested. The host harness is an API-contract proof, not an app implementation.

Official Sign in with ChatGPT remains a **secondary** research path. The [open-source overview](https://developers.openai.com/siwc/token-sharing-open-source) describes plan usage and dynamic registration. The [Android guide](https://developers.openai.com/siwc/native-mobile) describes Chrome Custom Tabs and an HTTPS App Link but no dedicated Android SDK or sample. The [open-source sign-in guide](https://developers.openai.com/siwc/token-sharing-open-source/sign-in) describes a loopback callback. Their compatibility in a backend-free Android app is unproved. A later SIWC proof must complete an eligible inference request, not merely sign in. No unofficial ChatGPT endpoints are candidates.

## Master resume ingestion proof

The master resume is an uploaded document, separate from the generated LaTeX source. LaTeX generation does not extract career facts from an arbitrary uploaded PDF. The Android [Storage Access Framework](https://developer.android.com/training/data-storage/shared/documents-files) can let a person select a document without broad storage permission. The platform [PdfRenderer.Page reference](https://developer.android.com/reference/android/graphics/pdf/PdfRenderer.Page) shows page rendering across older Android versions, while its text-content APIs are version-dependent; `minSdk 24` means a current framework API alone should not be assumed to cover text extraction on every supported device. [ML Kit text recognition](https://developers.google.com/ml-kit/vision/text-recognition/v2/android) is a possible on-device OCR experiment for scanned pages, with bundled versus downloaded-model trade-offs.

**Minimal proof:** Compare candidate on-device parsers on fictional one-column, two-column, and image-only PDFs, plus an invalid file. Measure extracted text fidelity, order, page coverage, latency, memory, APK impact, and error behavior on API 24 and a current API level. Keep OCR as a separate experiment. Decide PDF versus DOCX support from results, licensing, and maintenance costs, not from the mockup.

**Progress:** The [fictional PDF ingestion experiment](../research/ingestion_poc/RESULTS.md) ran PdfBox-Android on API 24, 33, and 35 emulators, plus a user-supplied API 37 run; the framework text API ran on API 35 and 37. It recovered embedded text but not two-column logical order; image-only PDFs yielded no text. A fictional PDF selected through the document picker was extracted from its content URI on an API 35 emulator. OCR, other document providers, physical-device performance, and broader fixtures remain open. No production parser has been chosen.

## Retrieval proof

Create a small labeled corpus of fictional structured career records and job descriptions. Compare: (1) sending all verified records as context when the corpus fits, (2) exact skill and keyword ranking, (3) on-device embeddings, and (4) a hybrid of exact and semantic matching. Keep record IDs through every result so generated claims can point back to their sources.

Measure relevant-record recall at a small context budget, exact skill-match handling, false matches, indexing time, query latency, memory, model size, and offline behavior on a representative device. The experiment should expose whether embeddings add meaningful value over a simpler baseline before a vector index is chosen.

## LaTeX output proof

Use a constrained resume template to generate `.tex` from verified structured records, compile it to PDF, update source content, and recompile. This fits the requested revision loop. On-device compilation is plausible: the open-source [TeXslate Android project](https://github.com/thobgg/TeXslate) reports using Tectonic through Rust/JNI, but it is a sizeable native component with font and package handling and a GPL-3.0 application license. Its [F-Droid release](https://f-droid.org/packages/de.bgg_home.texslate/) requires Android 8.0 or newer, above ResuFit's API 24 target. Treat it as evidence of feasibility, not code to copy or a selected dependency.

**Minimal proof:** Compile a fictional one-page resume and a long multipage revision on API 24 and a current device. Measure first-run package download, offline behavior, APK size, memory, compile time, PDF text selection, Unicode, page breaks, and error reporting. Escape user content inserted into templates, restrict TeX features that can read files or execute processes, and test malicious or malformed text. Keep the `.tex` source as the revision basis; do not edit PDF bytes to make a new resume. Decide engine and licensing only after measurement.

## Grounding proof

- **Grounding:** With fictional records, test prompts and validation rules against missing skills, conflicting dates, invented metrics, and unsupported summaries. Compare the produced claims with source record IDs. Human review remains required even if automated checking performs well.

## Order and exit criteria

1. Create a credential-free API test harness, then run one owner-supplied-key request locally when ready. Document the security boundary before treating direct mobile use as distributable.
2. Run master resume ingestion, retrieval, and LaTeX compilation proofs independently with fictional data.
3. Test grounding against the resulting structured data and `.tex` revision loop.
4. Keep SIWC as a secondary feasibility experiment.
5. Compare approaches, trade-offs, and measurements in a decision record before choosing technologies or changing the app architecture.

The [open behavior choices](FUNCTIONAL_REQUIREMENTS.md#open-behavior-choices) can be resolved as evidence arrives. No credentials or personal resumes are needed for the ingestion, retrieval, grounding, or LaTeX experiments.
