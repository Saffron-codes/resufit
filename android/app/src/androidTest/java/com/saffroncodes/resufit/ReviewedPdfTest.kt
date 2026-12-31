package com.saffroncodes.resufit

import android.graphics.pdf.PdfRenderer
import android.net.Uri
import android.os.Build
import android.os.ParcelFileDescriptor
import org.junit.Assume.assumeTrue
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.IOException
import java.io.OutputStream
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class ReviewedPdfTest {
    private val ids = listOf("F1")
    private val draft = ResumeDraft(
        "Fictional Android Developer", ids,
        "Reviewed the Élan Transit interface in Montréal.", ids, emptyList()
    )

    @Test
    fun rendersSingleAndMultiPageDrafts() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val file = File.createTempFile("reviewed", ".pdf", context.cacheDir)
        try {
            for (count in listOf(0, 20)) {
                val highlights = List(count) {
                    Highlight("Reviewed fictional transit screen $it. ".repeat(12), ids)
                }
                file.outputStream().use { ReviewedPdf.write(draft.copy(highlights = highlights), it) }
                PdfRenderer(ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY)).use { pdf ->
                    if (count == 0) assertEquals(1, pdf.pageCount)
                    else assertTrue(pdf.pageCount in 2..8)
                    repeat(pdf.pageCount) { index ->
                        pdf.openPage(index).use { page ->
                            assertEquals(595, page.width)
                            assertEquals(842, page.height)
                        }
                    }
                }
            }
        } finally {
            file.delete()
        }
    }

    @Test
    fun reviewedWordingReplacesOriginalAndOmitsEvidenceMetadata() {
        assumeTrue(Build.VERSION.SDK_INT >= 35)
        if (Build.VERSION.SDK_INT < 35) return
        val records = importedRecords(listOf("Sample Engineer\nOriginal sentence.\nRemoved sentence."))
        val review = DraftReview.start(localDraft(records), records)
            .edit(1, "Updated sentence.", listOf("P2"))
            .remove(2).approve(0).approve(1)
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val file = File.createTempFile("revised", ".pdf", context.cacheDir)
        try {
            file.outputStream().use { ReviewedPdf.write(requireNotNull(review.finished()), it) }
            PdfRenderer(ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY)).use { pdf ->
                pdf.openPage(0).use { page ->
                    val text = page.textContents.joinToString(" ") { it.text }
                    assertTrue("Sample Engineer" in text && "Updated sentence." in text)
                    assertTrue(listOf("Original", "Removed", "P1", "P2").none { it in text })
                }
            }
        } finally {
            file.delete()
        }
    }

    @Test(expected = IOException::class)
    fun propagatesDestinationFailure() {
        ReviewedPdf.write(draft, object : OutputStream() {
            override fun write(value: Int) = throw IOException("Fictional write failure")
        })
    }

    @Test
    fun oversizedBlockNeverWritesPartialOutput() {
        val output = ByteArrayOutputStream()
        val oversized = draft.copy(summary = "line\n".repeat(100))
        val result = runCatching { ReviewedPdf.write(oversized, output) }
        assertTrue(result.exceptionOrNull() is IllegalArgumentException)
        assertEquals(0, output.size())
    }

    @Test
    fun unavailableDocumentProviderKeepsApprovedReviewForRetry() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val review = DraftReview.start(draft, FictionalFixture.request.records)
            .approve(0).approve(1)
        val model = DraftViewModel()
        model.update(review)
        model.save(context.contentResolver, Uri.parse("content://com.saffroncodes.resufit.absent/document/1"))
        repeat(50) {
            if (!model.state.value.loading) return@repeat
            Thread.sleep(50)
        }
        assertEquals("Could not write the PDF. Choose a writable destination and retry.", model.state.value.error)
        assertNotNull(model.state.value.review?.finished())
    }
}
