# Native PDF output results

**Run date:** 30 December 2026. One run on a Pixel 7 API 33 emulator; these are observations, not benchmarks. Fixtures and app source: [this proof](README.md).

The isolated app renders a fixed fictional draft using Android `PdfDocument` and `StaticLayout`. It keeps each structured block together, starts a new A4 page when needed, and rejects content beyond eight pages. It also exercises a failing output stream without discarding the draft.

| Check | Result |
| --- | --- |
| Isolated debug build | Passed with Android Gradle Plugin 9.5.3; no third-party PDF dependency; standalone APK 895,393 bytes (not an incremental main-app size) |
| Private-file render | 2 A4 pages, 213,750 bytes, 103 ms (single run) |
| Page coverage | `pdfinfo` reported 2 pages; `pdftotext -layout` recovered notes 1–32, with notes 1–16 on page 1 and 17–32 on page 2 |
| Unicode and text extraction | `Avery Müller`, `Élan Transit`, `Résumé`, `Montréal`, en dash, and bullet glyph extracted |
| Document-picker export | Saved fictional PDF to emulator Downloads through `ACTION_CREATE_DOCUMENT`; returned “Export complete: 2 pages”; exported file was 213,750 bytes, 2 A4 pages, and all 32 notes extracted |
| Simulated failure and retry | Throwing `OutputStream` write and flush both yielded a retry message; Export remained available and the subsequent picker export succeeded |

`python3 check_pdf.py` passed against both the private fixture and the document-picker export. It checks page count, all 32 ordered note IDs, and several accented phrases; it does not validate visual layout or precise copy fidelity.

The first version passed a throwing destination stream directly to `PdfDocument.writeTo()`; on this emulator it returned without reporting the simulated `IOException`, causing false success. The proof now renders into a `ByteArrayOutputStream` and explicitly writes and flushes to the chosen destination. This surfaces both tested failures, but duplicates the PDF bytes in memory. The eight-page limit bounds pages, not byte size; production code would need a measured memory budget or a temporary-file copy path.

`pdftotext` found text objects and Unicode but rendered the common `fi` sequence in “fictional” as a `ﬁ` ligature. Exact text matching can therefore differ from the source string. The PDF is untagged; extraction does not prove that every viewer offers usable text selection or accessibility. The simulated sinks test the app's failure path, not a real document provider's mid-write failure. No visual layout review, bidirectional text, broad Unicode coverage, all-provider testing, or performance comparison across devices was done. The final resume data model and layout remain undecided.
