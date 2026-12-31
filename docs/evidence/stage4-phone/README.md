# Stage 4 physical phone verification — 31 December 2026

This run used a connected Samsung SM-S921B on Android 17 (API 37). All draft
records, selected PDFs, and exported PDFs were fictional. The existing debug
app was built with `-PresufitBackendUrl=http://127.0.0.1:8765/`, installed on
the phone, and connected to the loopback fictional FastAPI server through
`adb reverse tcp:8765 tcp:8765`. No provider key or live AI call was used.
The phone serial is omitted from this report.

## Automated verification

- The physical-phone debug build passed. The same branch had already passed
  `:app:testDebugUnitTest` (19 tests), `:app:assembleDebug`, and
  `:app:assembleRelease` in the [API 35 device run](../stage4-device/README.md).
  The merged release manifest has no internet permission or cleartext setting.
- `:app:connectedDebugAndroidTest` passed on this phone: 5 tests, 0 failures,
  0 errors. The four PDF cases cover one and multiple pages, edited content,
  destination failure, and oversized-block rejection. Gradle uninstalled the
  app after the run; the debug APK was reinstalled for manual testing.

## Manual phone results

- Generated a four-claim draft through the fictional backend. F1/F2 citations
  appeared. The review survived a rotation; the phone's original rotation
  settings were restored. [Start](01-start.png), [generated](02-generated.png),
  [rotation](03-rotation.png).
- Changed headline source selection, edited the headline with the on-screen
  keyboard, observed approval reset, and reapproved it. Scrolled to the
  highlights, removed one, and confirmed export stayed disabled until every
  retained claim was approved. UIAutomator exposed distinct F1/F2 checkbox
  descriptions with source ID, text, and claim. [Sources](04-sources.png),
  [keyboard](05-edit-keyboard.png), [export gate](06-export-gate.png),
  [accessibility nodes](source-accessibility-nodes.txt).
- Canceling Create Document retained the approved review. Export then produced
  the [reviewed A4 PDF](reviewed-fictional-phone.pdf), one page, with the edited
  headline and retained highlight. The removed highlight and source IDs are
  absent. [Ready](07-ready-export.png), [after cancellation](08-cancel-retained.png),
  [exported](09-exported.png).
- Opened the fictional three-line PDF from the local document picker on API 37.
  P1/P2/P3 appeared. With the backend stopped, approved all three and exported
  the [imported review](imported-reviewed-phone.pdf), one A4 page containing
  exactly those three lines. [Imported](10-imported.png),
  [ready to export](11-import-ready-export.png).
- With the backend unavailable, Generate showed a sanitized retryable error.
  Selecting an image-only PDF showed a recoverable import error. Restarting the
  fictional server and tapping Retry generated a cited draft again.
  [Backend failure](12-backend-failure.png),
  [image-only error](13-image-only-error.png),
  [retry success](14-retry-success.png).
- Inspected the dark theme, portrait and landscape layouts, keyboard resize,
  scrolling, and 1.3x system font scale. Text and controls were readable in
  the inspected screens. The original 1.0x font scale was restored.
  [Large text](15-large-text.png).

`pdftotext` recovered the intended fictional export content. It rendered the
`fi` in “fictional” as a ligature in one PDF, consistent with the earlier
platform PDF observation.

## Remaining limits and priority

There were no app failures in this phone run. Screen-reader traversal,
third-party document providers, manual multi-page preview, process-death
retention, and ViewModel recovery after a document-provider write failure remain
unverified. PDF pagination and writer failure are covered by instrumentation,
not by a manual phone export. Prioritize a screen-reader pass and the remaining
document-provider failure paths before widening the feature scope.
