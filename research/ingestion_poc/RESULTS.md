# Fictional PDF ingestion results

**Run date:** 30 December 2026. Source and fixtures: [this proof](README.md). API 24, 33, and 35 were local emulator runs; API 37 is a user-supplied run log. These are single runs, so timing and heap figures are observations, not benchmarks. The first PdfBox extraction includes cold initialization. The standalone debug APK was 9.6 MiB including its dependencies and generated fixture assets; this is not an incremental size measurement for the ResuFit app.

## Host fixture check

Poppler `pdftotext -raw` and `-layout` both found all four expected phrases in the two-page PDF and all six in the two-column PDF. Neither preserved the intended left-column-then-right-column order in the two-column case. The image-only PDF produced zero characters; the invalid file failed to parse. This confirmed that the generated fixtures exercise the intended cases before the Android runs.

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
