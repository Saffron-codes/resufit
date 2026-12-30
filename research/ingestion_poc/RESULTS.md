# Fictional PDF ingestion results

**Run date:** 30 December 2026. Source and fixtures: [this proof](README.md). API 24, 33, and 35 were local emulator runs; API 37 is a user-supplied run log. These are single runs, so timing and heap figures are observations, not benchmarks. The first PdfBox extraction includes cold initialization. The standalone debug APK was 9.6 MiB including its dependencies and generated fixture assets; this is not an incremental size measurement for the ResuFit app.

## Host fixture check

Poppler `pdftotext -raw` and `-layout` both found all four expected phrases in the two-page PDF and all six in the two-column PDF. Neither preserved the intended left-column-then-right-column order in the two-column case. The image-only PDF produced zero characters and **0/4** of its expected phrases; the invalid file failed to parse. This confirmed that the generated fixtures exercise the intended cases before the Android runs.

## Android results

| Fixture | API 24 PdfBox | API 33 PdfBox | API 35 PdfBox / framework | API 37 PdfBox / framework |
| --- | --- | --- | --- | --- |
| Two-page text PDF | 2 pages; all 4 phrases found | Same | Both: 2 pages; all 4 phrases found | Both: 2 pages; all 4 phrases found |
| Two-column text PDF | All 6 phrases found; logical order failed with sorting on or off | Same | Both: all 6 phrases found; logical order failed | Both: all 6 phrases found; logical order failed |
| Image-only PDF | 0 text characters | 0 text characters | Both: 0 text characters | Both: 0 text characters |
| Invalid `.pdf` | `IOException` | `IOException` | Both: `IOException` | Both: `IOException` |

API 24 and 33 correctly report framework text extraction as unavailable. The framework's [`getTextContents()`](https://developer.android.com/reference/android/graphics/pdf/PdfRenderer.Page#getTextContents()) was added in API 35. PdfBox's [`PDFTextStripper`](https://github.com/TomRoush/PdfBox-Android/blob/master/library/src/main/java/com/tom_roush/pdfbox/text/PDFTextStripper.java) notes that PDF drawing order and positional sorting do not guarantee logical reading order; the fixture reproduced that issue.

| Observation | API 24 | API 33 | API 35 | API 37 |
| --- | ---: | ---: | ---: | ---: |
| First PdfBox extraction, 2 pages | 872 ms; ~2,714 KiB heap delta | 3,230 ms; ~9,981 KiB | 4,845 ms; ~9,722 KiB | 787 ms; ~9,868 KiB |
| Subsequent PdfBox extraction of same file with positional sorting | 104 ms; ~1,515 KiB | 208 ms; ~1,064 KiB | 74 ms; ~988 KiB | 16 ms; ~992 KiB |
| Framework extraction of same file | Unavailable | Unavailable | 187 ms; ~0 KiB observed heap delta | 321 ms; ~0 KiB observed heap delta |

These samples cannot support a fair speed or memory ranking. The APIs ran in a fixed sequence, caches and JIT warmed, and the heap delta is not a peak measurement. Repeat randomized runs on real devices before any performance decision.

## Document picker check

On the API 35 Pixel 9 emulator, the standalone app selected the fictional `one_column.pdf` fixture from Downloads through Android's document picker. It read the returned content URI directly, without copying or retaining the selected document. PDFBox reported 2 pages and 331 characters; the framework reported 2 pages and 340 characters. The on-screen PDFBox text contained the expected fictional name and employer. This checks one local Downloads provider path, not all document providers or persistent grants.

## Interpretation and next checks

PdfBox-Android is a viable **candidate** for embedded-text extraction across the tested API 24, 33, 35, and 37 runs. The framework path helps on API 35+ but cannot be the only path with `minSdk 24`. Scanned resumes need OCR or a clear manual-entry route. Two-column resumes need layout-aware reconstruction or visible human correction even when every word is present. No parser or input-format policy is selected yet.

## Bundled OCR follow-up

The isolated app rendered the clean fictional `image_only.pdf` page with `PdfRenderer` and passed the 1224 × 1584 bitmap to [ML Kit's bundled Latin text recognizer](https://developers.google.com/ml-kit/vision/text-recognition/v2/android). On two Pixel 7 API 33 emulator runs, it recovered **4/4** expected phrases and 61 characters each time. The final run used the APK without network permissions: rendering took 494 ms, recognition 673 ms, and the measured total was 1,211 ms. The observed Java heap before/after delta was about 18,090 KiB, not peak memory. The prior embedded-text path found zero characters on the same fixture, while host `pdftotext` found 0/4 expected phrases.

The universal debug APK with bundled OCR was 55,582,360 bytes (53.0 MiB); building the same isolated project before adding OCR gave 9,980,581 bytes (9.5 MiB). This 43.5 MiB difference includes the recognizer dependency and its packaged native ABIs and is not an incremental size estimate for a production ABI split. The final merged manifest has neither internet nor network-state permission. [Google's model options](https://developers.google.com/ml-kit/vision/text-recognition/v2/android) describe the bundled model's size cost and immediate availability versus the smaller Play services model's dynamic download. This single clean English-language fixture establishes a working offline candidate, not accuracy, memory safety, or a production OCR choice. The invalid PDF is checked by the existing extraction paths and was not rendered for OCR; timeout and out-of-memory behavior are also unmeasured. Test noisy and multi-page scans, other scripts, and physical devices before selecting an OCR path; human verification remains required.
