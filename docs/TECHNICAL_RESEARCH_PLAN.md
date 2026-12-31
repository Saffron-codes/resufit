# ResuFit technical research and proof-of-concept plan

**Status:** Stage 4 in progress. Research snapshot: 30 December 2026. The hybrid direction was subsequently approved: local Android profile and saved resumes, with a small stateless backend in this repository for cloud AI. LaTeX work was stopped. Earlier experiments below remain historical evidence. Use fictional fixtures only.

## Entry and provider direction

Onboarding starts directly with master resume upload. Google sign-in is unnecessary for a local profile and is removed from the current plan. AI configuration is optional until an AI operation is requested.

The first provider experiment was direct OpenAI API access using a user-supplied key in a host-side harness. The hybrid direction now places the provider key in the backend. [OpenAI's key-safety guidance](https://help.openai.com/en/articles/5112595-best-practices-for-api-key-safety) says not to deploy API keys in mobile clients and not to share or commit them. Do not put a key in source, Gradle properties, a built APK, test fixtures, logs, or this conversation. A real key is not needed to build the test harness; the owner can enter a restricted test key locally when it is time for a live request.

**Minimal API proof:** With fictional input and a restricted test project, send one request to the supported API, handle success, invalid key, unavailable network, and rate or spending limits. The separate stateless backend now handles AI drafting and holds the provider key. Public backend authentication and cost controls are still required before distribution.

**Progress:** The isolated [host-side API harness](../research/api_poc/README.md) passed an offline fixture and five checks for request contents, credential isolation, non-retry behavior, and sanitized errors. It is an API-contract proof; the Android-to-backend proof below adds an app request path. No live provider request has been made.

**Android-to-backend proof (30 December 2026):** The approved [Stage 4 plan](STAGE4_ANDROID_BACKEND_PLAN.md) is implemented in the main Android app as a debug research screen with fixed fictional records. It posts to the stateless FastAPI backend off the UI thread, shows loading, sanitized retryable errors, and a cited draft, and retains state across rotation. The debug build alone has localhost cleartext and internet permission. The provider key remains in the backend environment. A Stage 4 contract follow-up added source IDs for headline and summary as well as highlights; the Android screen displays all three and rejects missing or unknown IDs. This expands the provider response and Android contract but makes those claims traceable. The cited IDs are checked against submitted IDs on both sides, yet this still does not establish factual support for every statement.

The backend HTTP layer was migrated from the Python standard library server to FastAPI at the project owner's direction. FastAPI makes the route and response behavior easier to extend and test, while adding Python dependencies and leaving deployment concerns unchanged. Provider I/O runs in a worker thread so a slow cloud call does not block the server's event loop. This migration does not settle public authentication or hosting.

Setup: from `backend/`, install `requirements.txt` in a local virtual environment and run `python3 fictional_server.py` for offline success. From `android/`, build with `./gradlew :app:assembleDebug`. The emulator uses `http://10.0.2.2:8765/` by default. For a physical device connected with USB debugging, run `adb reverse tcp:8765 tcp:8765` and build with `./gradlew :app:assembleDebug -PresufitBackendUrl=http://127.0.0.1:8765/`; install the debug APK. The development backend stays bound to `127.0.0.1`. Run `env -u OPENAI_API_KEY -u OPENAI_MODEL python3 backend.py` to exercise the unconfigured-provider state, or `python3 fictional_server.py --malformed-http` for malformed-response recovery. Stop one server before starting another. A live request is optional: configure a restricted key and model only in the local backend process, run `python3 backend.py`, then tap the same action once. Do not send real career data through this proof.

Verification: `python3 -m unittest -v` passed 11 FastAPI backend tests, including real loopback HTTP requests through a fake provider and rejection of unsupported source IDs. `./gradlew :app:testDebugUnitTest :app:assembleDebug :app:assembleRelease --no-configuration-cache` passed for the initial proof; the revised citation contract then passed debug unit tests and `assembleDebug`. The merged release manifest has no internet permission or cleartext configuration. On a Pixel 7 API 33 emulator, the offline screen request displayed the fictional headline, summary, both highlights, and IDs F1/F2; after the citation revision it also displayed headline source F1 and summary sources F1/F2. Backend unavailable and unconfigured-provider runs showed a retryable generic error; a malformed 200 response showed the unreadable-draft error; retry against the restored fake backend displayed the cited draft. The headline remained after rotation. No live provider call was made, so provider behavior and cost controls remain unverified.

Official Sign in with ChatGPT remains a **secondary** research path. The [open-source overview](https://developers.openai.com/siwc/token-sharing-open-source) describes plan usage and dynamic registration. The [Android guide](https://developers.openai.com/siwc/native-mobile) describes Chrome Custom Tabs and an HTTPS App Link but no dedicated Android SDK or sample. The [open-source sign-in guide](https://developers.openai.com/siwc/token-sharing-open-source/sign-in) describes a loopback callback. Their compatibility in a backend-free Android app is unproved. A later SIWC proof must complete an eligible inference request, not merely sign in. No unofficial ChatGPT endpoints are candidates.

## Master resume ingestion proof

The master resume is an uploaded document, separate from the generated draft. PDF output does not extract career facts from an arbitrary uploaded PDF. The Android [Storage Access Framework](https://developer.android.com/training/data-storage/shared/documents-files) can let a person select a document without broad storage permission. The platform [PdfRenderer.Page reference](https://developer.android.com/reference/android/graphics/pdf/PdfRenderer.Page) shows page rendering across older Android versions, while its text-content APIs are version-dependent; `minSdk 24` means a current framework API alone should not be assumed to cover text extraction on every supported device. [ML Kit text recognition](https://developers.google.com/ml-kit/vision/text-recognition/v2/android) is a possible on-device OCR experiment for scanned pages, with bundled versus downloaded-model trade-offs.

**Minimal proof:** Compare candidate on-device parsers on fictional one-column, two-column, and image-only PDFs, plus an invalid file. Measure extracted text fidelity, order, page coverage, latency, memory, APK impact, and error behavior on API 24 and a current API level. Keep OCR as a separate experiment. Decide PDF versus DOCX support from results, licensing, and maintenance costs, not from the mockup.

**Progress:** The [fictional PDF ingestion experiment](../research/ingestion_poc/RESULTS.md) ran PdfBox-Android on API 24, 33, and 35 emulators, plus a user-supplied API 37 run; the framework text API ran on API 35 and 37. It recovered embedded text but not two-column logical order; image-only PDFs yielded no text. A fictional PDF selected through the document picker was extracted from its content URI on an API 35 emulator. OCR, other document providers, physical-device performance, and broader fixtures remain open. No production parser has been chosen.

**OCR follow-up:** The [isolated bundled OCR proof](../research/ingestion_poc/RESULTS.md) rendered the fictional image-only PDF and recovered all four expected phrases on an API 33 emulator after removing the OCR dependency's merged network permissions. This single clean fixture does not establish reading order, broader scan quality, handwriting, other scripts, or performance on physical devices. The scanned-PDF fallback and production OCR dependency remain open decisions.

## Retrieval proof

Create a small labeled corpus of fictional structured career records and job descriptions. Compare: (1) sending all verified records as context when the corpus fits, (2) exact skill and keyword ranking, (3) on-device embeddings, and (4) a hybrid of exact and semantic matching. Keep record IDs through every result so generated claims can point back to their sources.

Measure relevant-record recall at a small context budget, exact skill-match handling, false matches, indexing time, query latency, memory, model size, and offline behavior on a representative device. The experiment should expose whether embeddings add meaningful value over a simpler baseline before a vector index is chosen.

**Progress:** The isolated [fictional retrieval experiment](../research/retrieval_poc/RESULTS.md) compared full context, structured skill and keyword ranking, on-device same-head embeddings, and hybrid rank fusion on 14 records and 5 jobs. The API 37 device run produced vectors without internet permission. At top 3, lexical, embedding, and hybrid methods each found 8 of 10 labeled relevant pairs; embeddings added no overall recall and the isolated APK was large. The corpus is too small and model mode too limited for a production choice; a query/document embedding test and larger held-out corpus remain open.

**Follow-up:** A [separate fictional evaluation corpus](../research/retrieval_poc/HELDOUT_RESULTS.md) has 24 records, 10 jobs, and 13 hand-labeled relevant pairs. With the original rules at top 3, lexical ranking found 11/13 pairs and selected 10 records outside the labels. It covered all 27 supported exact skill occurrences, missed two paraphrased records, and made one false selection for a job whose required skills were unsupported. These labels were authored within the project, so the result is a broader stress check rather than an independent benchmark. Matching semantic vectors are not yet available for this corpus; no production retriever is selected.

## PDF output

The LaTeX experiment was discontinued. Render the reviewed structured draft to PDF in the native Android app, then test pagination, text selection, Unicode, and export failure handling with fictional data.

**Native PDF follow-up:** An [isolated platform-PDF proof](../research/pdf_output_poc/RESULTS.md) rendered and exported a fixed fictional reviewed draft through Android's document picker on an API 33 emulator. Its two-page PDF retained all 32 highlights and accented text in host extraction. Simulated destination write and flush failures produced a retry state while preserving the draft. The platform writer did not surface a simulated destination error directly, so the proof buffers the bounded PDF before copying it to the output stream; that adds memory cost. The output is untagged, a `fi` ligature changed exact extracted text, and viewer text selection, accessibility, larger layouts, and provider failures need further checks before production integration.

## Grounding proof

- **Grounding:** With fictional records, test prompts and validation rules against missing skills, conflicting dates, invented metrics, and unsupported summaries. Compare the produced claims with source record IDs. Human review remains required even if automated checking performs well.

**First offline check:** The [fictional grounding sanity check](../research/grounding_poc/RESULTS.md) exercised the backend's actual source-ID validator on 11 labeled drafts. It rejected only the unknown ID among eight unsupported drafts. Strict cited-highlight text containment rejected six of eight unsupported drafts but accepted an unsupported headline and summary and rejected two supported rewrites. Experimental number, skill, and seniority warnings flagged seven of eight unsupported drafts but also warned on a supported wording variant. These authored examples expose validation gaps; they are not model accuracy evidence or a production rule. The revised response now cites headline and summary records too, so warning evidence is scoped to the cited records. Broader independent labels remain a research need.

**Offline review follow-up:** The [interactive fictional review](../research/review_poc/README.md) connects lexical retrieval, backend payload and citation checks, a deterministic draft, and human edits with renewed approval. An optional exact-skill filter reduced selections outside the labels from 10 to 5 on the second corpus while retaining 11/13 relevant pairs. It did not improve the original corpus. Android review and the handoff to native PDF remain untested.

## Order and exit criteria

1. Complete a fictional end-to-end AI request through `backend/` and `android/`. Keep the provider key server-side.
2. Continue master resume ingestion and retrieval proofs as needed for the core flow. Use native Android PDF rendering.
3. Test grounding against the resulting structured draft and native PDF revision loop.
4. Defer SIWC unless the backend approach proves insufficient.
5. Keep the backend stateless and local-first data on Android. Before public deployment, design authentication, HTTPS, abuse controls, and spending limits; the local development server is not a production deployment.

The [open behavior choices](FUNCTIONAL_REQUIREMENTS.md#open-behavior-choices) can be resolved as evidence arrives. No credentials or personal resumes are needed for ingestion, retrieval, grounding, or native PDF experiments.

## Android review and export follow-up

The debug main screen now offers two separate fictional paths into the same in-memory
review. Generate uses the fixed F1/F2 request above. On Android 15 (API 35) or
newer, Open local PDF reads embedded text through the system picker and platform
PDF renderer. Imported lines never enter the backend request. No storage permission,
provider key, additional library or remote profile store is needed.

For the local path, select a trusted, single-column fictional PDF with selectable
text. The provider must supply a seekable, known-size file up to 4 MiB. Use 1–4
pages, each with readable text, and 2–20 nonblank lines total, up to 1,000
characters per line. The first line becomes the headline, the second becomes
the summary and the rest become highlights. For example, use these three lines.

```text
Fictional mobile developer
Built a transit app at Example Studio.
Tested accessible ticket screens.
```

This positional mapping can misinterpret wrapped lines, columns, headers and
footers. Check against the original. There is no OCR, semantic field extraction,
profile persistence or retrieval over imported records. Review survives rotation
via ViewModel but is lost on process death. The Android proof uses explicit human
checks. The host prototype's anchor warnings are separate.

### Device validation checklist

1. From android/ run `./gradlew :app:testDebugUnitTest :app:assembleDebug :app:assembleRelease :app:connectedDebugAndroidTest` with an API 35+ device and the project's SDK. Inspect the merged release manifest for internet permission and cleartext configuration.
2. Run the fictional server as above and generate. Check F1/F2 evidence, rotate, edit text, change sources, remove a highlight and verify export requires approval of all remaining claims. Change an approved claim and verify it needs approval again.
3. Export through Create Document. Cancel once, retry, inspect the PDF for edited text, absence of source IDs and removed highlights, and page boundaries. A write error should keep the review available. The writer buffers up to eight pages and rejects single blocks taller than one page.
4. Discard, stop the server and open the fictional text PDF. Check P1–P3, revise and export offline. Try an image-only PDF and verify recovery. On older devices check that generation and export remain available without import.

Host verification used Kotlin 2.2.10 and JUnit directly (16 tests), the local
fictional FastAPI server with the Kotlin HTTP client and edit/reapproval flow,
and 39 Python tests. The environment lacked an Android SDK. These checks do
not verify compilation of the Android UI, document providers or PDF rendering.

**31 December 2026 follow-up:** The Android build, API 35 emulator workflow,
instrumentation tests, release-manifest check, and fictional import/export
checks in this list have now been run. See the [device evidence and remaining
limits](evidence/stage4-device/README.md). The earlier host-only paragraph above
describes the state before this device run.

**Physical-phone follow-up:** The debug app and all five instrumentation tests
also passed on a Samsung Android 17 (API 37) phone. The fictional backend,
citations, editing and reapproval, export gating and cancellation, local PDF
import and offline export, backend retry, and image-only import error were
verified there. See the [phone evidence and remaining limits](evidence/stage4-phone/README.md).

**Next work:** Follow the [Codex Cloud handoff](CODEX_CLOUD_HANDOFF.md) to close
remaining Stage 4 checks, then present technology choices for Stage 5 before
moving into data modeling and architecture.
