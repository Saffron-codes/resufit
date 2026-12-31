# Stage 4 Android device verification — 31 December 2026

All career data and PDFs in this folder are fictional. Tests ran on the existing
`research/stage4-grounding-evaluation` branch, starting at `33a5c5d`. The device
was the `nambu_test` Android 15 (API 35) x86_64 emulator. No physical phone was
connected. The debug app used its default `http://10.0.2.2:8765/` address to
reach the loopback fictional FastAPI server; no provider key or live AI call was
used. `adb reverse tcp:8765 tcp:8765` was also verified on the emulator, but the
app did not need it with this build configuration.

## Environment and automated results

- Android SDK: `/home/saffron/Android/Sdk`, installed platforms 28, 30, 31,
  33–37, platform tools ADB 37.0.3, emulator 37.3.10.0. JDK 21.0.13.1 was the
  launcher; the Gradle daemon used the configured Java 25 toolchain. Wrapper:
  Gradle 9.6.0.
- `./gradlew :app:testDebugUnitTest :app:assembleDebug :app:assembleRelease
  --no-configuration-cache --offline`: passed (19 unit tests). The merged release
  manifest contains neither `android.permission.INTERNET` nor a cleartext
  traffic setting.
- `./gradlew :app:connectedDebugAndroidTest --no-configuration-cache`: passed
  on `nambu_test` API 35 (5 tests, 0 failures); the post-fix offline rerun passed
  on `flutter_emulator` API 35 (5 tests, 0 failures). The four PDF tests covered single and multi
  page output, edited text and omitted evidence metadata, destination failure,
  and an oversized block without partial output. The first offline attempt
  could not resolve Gradle's uncached UTP artifact; the rerun resolved it.
- FastAPI backend: 13 tests passed in `/tmp/resufit-backend-venv`. Review proof:
  17 tests passed; grounding proof: 6; retrieval proof: 5; API harness: 5.
  Review and grounding tests need the backend virtual environment. Running them
  with system Python failed because `uvicorn` was not installed there.

## Manual emulator observations

- Generated a cited four-claim fictional draft through the running backend.
  F1/F2 appeared with headline, summary, and highlights. The draft remained
  after portrait/landscape rotation. [Generated](02-generated.png),
  [sources](04-sources.png), [landscape](03-rotation.png).
- Toggled F2 on and off for the headline, approved it, edited it with the
  on-screen keyboard, observed approval reset, and reapproved. Scrolling kept
  the review usable. [Approved](05-approved.png),
  [keyboard and reset](06-edit-keyboard.png),
  [reapproved](07-reapproved-scroll.png).
- Export stayed disabled with one unapproved highlight. Removing that highlight
  enabled export. Canceling Create Document retained the review. The saved
  [reviewed PDF](reviewed-fictional-resume.pdf) is A4, one page, and contains the
  edited headline and retained highlight; it omits the removed highlight and
  source IDs. [Disabled](10-export-disabled.png),
  [ready](11-ready-export.png), [after cancellation](13-cancel-retained.png).
- Opened the local [three-line PDF fixture](fictional-import.pdf) through the
  document picker. The review showed P1/P2/P3. With the backend stopped, all
  three claims were approved and exported to [imported-reviewed.pdf](imported-reviewed.pdf),
  an A4 one-page file containing exactly those lines. [Imported](15-imported.png),
  [P3 and approvals](16-imported-bottom.png).
- With the backend stopped, generation showed a sanitized retryable error.
  Selecting an image-only fictional PDF showed a recoverable import error. After
  restarting the backend, Retry generated a cited draft. [Backend error](18-backend-failure.png),
  [image-only error](17-image-only-error.png),
  [retry success](19-retry-success.png).
- Inspected portrait and landscape layouts, keyboard resize, vertical scrolling,
  dark theme, and 1.3x system font scale. Text and controls remained legible
  and reachable in the inspected screens. [Dark theme](20-dark-mode.png),
  [large text](21-large-text.png). UIAutomator found empty accessibility labels
  on source checkboxes; the fix labels each with its source ID, text, and claim.
  [Post-fix UIAutomator nodes](source-accessibility-nodes.txt) show distinct F1
  and F2 descriptions on the rebuilt app.

## Limits and next checks

The emulators were unstable: `Pixel_9` crashed during initial boot, and
`nambu_test` exited twice during the session. The first post-fix instrumentation
attempt found no connected device; the next run on `flutter_emulator` passed.
On startup the API 35 AVDs occasionally showed a System UI not responding dialog, then recovered after
choosing Wait. This did not occur inside ResuFit. No physical-device behavior,
screen-reader traversal, third-party document provider, manual multi-page
preview, process-death retention, or ViewModel recovery from a document-provider
write failure was verified. The existing Android PDF instrumentation tests do
cover pagination and destination failure at the writer level. Text extraction
from the exported PDF substitutes a `fi` ligature in “fictional,” an existing
platform-PDF limitation. The PDF is untagged. Prioritize physical-device and
screen-reader runs, then provider failure and larger-layout PDF checks.
