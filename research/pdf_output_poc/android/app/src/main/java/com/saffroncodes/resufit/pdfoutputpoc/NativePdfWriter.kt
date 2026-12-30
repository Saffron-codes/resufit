package com.saffroncodes.resufit.pdfoutputpoc

import android.graphics.Color
import android.graphics.Paint
import android.graphics.pdf.PdfDocument
import android.text.Layout
import android.text.StaticLayout
import android.text.TextPaint
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.io.OutputStream

internal data class ReviewedDraft(
    val name: String,
    val headline: String,
    val summary: String,
    val highlights: List<String>
)

/** Platform-PDF experiment. Blocks stay together and page count is bounded. */
internal class NativePdfWriter {
    private val pageWidth = 595 // A4 at 72 points per inch.
    private val pageHeight = 842
    private val margin = 48
    private val bottom = pageHeight - margin - 24
    private val maxPages = 8

    fun write(draft: ReviewedDraft, output: OutputStream): Int {
        val document = PdfDocument()
        var page: PdfDocument.Page? = null
        var pageNumber = 0
        var y = margin

        fun finishPage() {
            val current = page ?: return
            val footer = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                color = Color.DKGRAY
                textSize = 9f
            }
            current.canvas.drawText("Page $pageNumber", margin.toFloat(), (pageHeight - margin).toFloat(), footer)
            document.finishPage(current)
            page = null
        }

        fun newPage() {
            finishPage()
            if (pageNumber == maxPages) throw IllegalArgumentException("Draft exceeds the eight-page proof limit.")
            pageNumber++
            page = document.startPage(PdfDocument.PageInfo.Builder(pageWidth, pageHeight, pageNumber).create())
            y = margin
        }

        fun block(text: String, size: Float, bold: Boolean, gap: Int) {
            val paint = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
                color = Color.BLACK
                textSize = size
                typeface = if (bold) android.graphics.Typeface.DEFAULT_BOLD else android.graphics.Typeface.DEFAULT
            }
            val layout = StaticLayout.Builder.obtain(text, 0, text.length, paint, pageWidth - 2 * margin)
                .setAlignment(Layout.Alignment.ALIGN_NORMAL)
                .setIncludePad(false)
                .build()
            if (layout.height + gap > bottom - margin) {
                throw IllegalArgumentException("A draft block is too long for one page.")
            }
            if (page == null || y + layout.height + gap > bottom) newPage()
            val canvas = requireNotNull(page).canvas
            canvas.save()
            canvas.translate(margin.toFloat(), y.toFloat())
            layout.draw(canvas)
            canvas.restore()
            y += layout.height + gap
        }

        try {
            block(draft.name, 20f, true, 8)
            block(draft.headline, 12f, true, 16)
            block("Résumé", 13f, true, 6)
            block(draft.summary, 11f, false, 14)
            block("Highlights", 13f, true, 8)
            draft.highlights.forEach { block("• $it", 11f, false, 8) }
            finishPage()
            // PdfDocument's native write path may not propagate a destination stream's
            // IOException. Copying the finished PDF ourselves makes write/flush failures visible.
            val buffer = ByteArrayOutputStream()
            document.writeTo(buffer)
            if (buffer.size() == 0) throw IOException("PDF renderer returned no bytes.")
            output.write(buffer.toByteArray())
            output.flush()
            return pageNumber
        } finally {
            page?.let(document::finishPage)
            document.close()
        }
    }
}

internal object FictionalDraft {
    val value = ReviewedDraft(
        name = "Avery Müller",
        headline = "Fictional Android Developer · Bengaluru – Montréal",
        summary = "Built accessible Kotlin screens for the fictional Élan Transit app. Reviewed UI labels and navigation for clarity. This fictional résumé is an export fixture only.",
        highlights = (1..32).map { number ->
            "Fictional project note $number: designed a Kotlin screen for Élan Transit, documented its labels, and reviewed the result against fictional source record F1."
        }
    )
}
