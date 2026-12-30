# Master resume ingestion proof of concept

This stage 4 experiment uses **fictional PDFs only**. It is separate from the ResuFit app and does not choose a production parser. It checks embedded-text extraction, page coverage, invalid files, and reading order. The uploaded master resume remains a different input from the generated draft.

## Reproduce the fixtures and host baseline

Requirements on the development host: Python 3, Pillow (only to create the image-only PDF), Poppler's `pdftotext` and `pdfinfo`.

```sh
cd research/ingestion_poc
python3 generate_fixtures.py
python3 host_baseline.py
```

The generator writes four files and a manifest under ignored `generated/`: a two-page text resume, a one-page two-column text resume whose drawing order alternates columns, an image-only resume, and a non-PDF file with a `.pdf` suffix. `host_baseline.py` writes `generated/host_results.json`. Host results are a fixture sanity check, **not Android parser results**.

## Build and run the isolated Android app

The standalone project in [android/](android/) has `minSdk 24` and does not modify the main `:app` module. It uses [PdfBox-Android](https://github.com/TomRoush/PdfBox-Android) experimentally because that library documents text extraction, API 19+ support, and an Apache 2.0 license. On API 35+, it also calls the framework's [PDF text-content API](https://developer.android.com/reference/android/graphics/pdf/PdfRenderer.Page#getTextContents()); that API is unavailable on older devices. No internet permission or real resume is included in the POC app.

After generating fixtures, build the standalone project with the repository's Gradle wrapper:

```sh
cd android
../../../android/gradlew :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n com.saffroncodes.resufit.ingestionpoc/.MainActivity
adb logcat -d -s ResuFitIngestion:I '*:S'
```

The screen and `ResuFitIngestion` log tag show per-file results. Timings include file loading; the heap delta is a rough before/after observation, not peak memory. See [RESULTS.md](RESULTS.md) for the measured runs.

## Bundled OCR check for the fictional scan

The same isolated app renders `image_only.pdf` at 1224 × 1584 pixels with Android `PdfRenderer`, then runs the [bundled ML Kit Latin text recognizer](https://developers.google.com/ml-kit/vision/text-recognition/v2/android) on the bitmap. The bundled `com.google.mlkit:text-recognition:16.0.1` model is present at install time; the app removes network permissions merged by its dependencies. The OCR result is shown on screen, while logcat records only phrase counts, timings, bitmap dimensions, and a rough heap delta. The four expected phrases are fixed in the fictional fixture manifest. No OCR text or PDF contents are logged.

This is a separate experiment for image-only PDFs, not a parser selection. Google's guide says a bundled model increases app size but avoids first-use model download; the Play services option is smaller but needs a dynamic model download. This proof tests the former so that an offline scan can be measured without setup uncertainty. It does not test other scripts, noisy scans, or on-device extraction from arbitrary picker URIs.

Tap **Choose PDF** to select a PDF through Android's document picker. The app reads the returned content URI directly, shows page and character counts for PDFBox and (on API 35+) the framework, and displays up to 12,000 extracted characters from PDFBox so reading order can be checked. It does not save the selected file, retain a URI grant, or log its extracted text. Use fictional documents for reproducible research; if trying a personal resume, keep its screen contents private.

To put a fictional fixture in the emulator's Downloads folder for the picker test:

```sh
adb push ../generated/one_column.pdf /sdcard/Download/resufit-fictional-resume.pdf
```

Run the app, tap **Choose PDF**, and select that file from Downloads. The asset checks still run automatically on launch.

## What remains open

- Repeat on physical devices and with a larger corpus. This proof ran API 24, 33, and 35 emulators, but does not establish production performance.
- Expand the corpus with more fictional layouts, Unicode, encrypted, malformed, large, and password-protected PDFs.
- Broaden the new bundled OCR check beyond one clean fictional Latin scan, including noisy images, other scripts, and page-count or memory limits. Text extraction alone returned no text.
- Decide whether to support DOCX after its own ingestion proof; this experiment covers PDF only.
- Test document-provider variations and whether persistent URI grants are needed in a later integration proof. This proof reads a selected PDF only for the current activity run.

Do not infer that successful phrase extraction is enough to create verified career records. The user still needs the profile review and correction step.
