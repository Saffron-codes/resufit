# Native PDF output proof of concept

This isolated Stage 4 Android app renders a fixed, fictional reviewed resume draft with the platform `PdfDocument` API. It does not choose the final resume layout or integrate PDF export into the main app. No third-party rendering library, network permission, or real career data is used.

## Run

From `research/pdf_output_poc/android/`:

```sh
../../../android/gradlew :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n com.saffroncodes.resufit.pdfoutputpoc/.MainActivity
```

The app creates `files/fictional_resume.pdf` in its private directory on launch. The screen shows page count, bytes, and elapsed time; log tag `ResuFitPdfOutput` records only those metrics. To inspect it on the host without making it public:

```sh
adb exec-out run-as com.saffroncodes.resufit.pdfoutputpoc cat files/fictional_resume.pdf > /tmp/resufit-fictional-resume.pdf
pdfinfo /tmp/resufit-fictional-resume.pdf
pdftotext -layout /tmp/resufit-fictional-resume.pdf -
python3 ../check_pdf.py /tmp/resufit-fictional-resume.pdf
```

Tap **Export fictional PDF** to choose a destination through Android's document picker. Tap **Simulate export failure** to send the same draft to sinks that throw `IOException` on write and flush; the app then shows a retry message and keeps Export available. The private fixture is a measurement artifact; the document-picker path is the actual export path under test. The writer buffers the complete PDF in memory before copying it to the chosen stream because the platform writer did not propagate a simulated destination failure directly. This adds memory overhead; only text and a bounded eight pages are exercised here.

## What to check

- Page count stays within the eight-page proof limit and all 32 fictional highlights appear in extracted text.
- The accented name and company, en dash, and résumé heading remain legible and extractable.
- A failed write leaves the reviewed draft available for another export attempt.
- Text selection can be assessed with a PDF viewer; `pdftotext` checks extractable text but does not by itself prove every viewer's selection behavior.

See [RESULTS.md](RESULTS.md) for measured runs and limitations.
