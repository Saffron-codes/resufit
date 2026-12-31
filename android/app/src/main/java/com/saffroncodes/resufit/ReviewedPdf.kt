package com.saffroncodes.resufit

import android.graphics.Color
import android.graphics.Paint
import android.graphics.pdf.PdfDocument
import android.text.Layout
import android.text.StaticLayout
import android.text.TextPaint
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.io.OutputStream

/** Platform-PDF experiment. Blocks stay together and page count is bounded. */
internal object ReviewedPdf {
    private val pageWidth = 595 // A4 at 72 points per inch.
    private val pageHeight = 842
    private val margin = 48
    private val bottom = pageHeight - margin - 24
    private val maxPages = 8

    fun write(draft: ResumeDraft, output: OutputStream) {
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
            // Only the reviewed wording is exported. Source IDs stay in the review UI.
            block(draft.headline, 20f, true, 16)
            block(draft.summary, 11f, false, 14)
            draft.highlights.forEach { block("• ${it.text}", 11f, false, 8) }
            finishPage()
            // PdfDocument's native write path may not propagate a destination stream's
            // IOException. Copying the finished PDF ourselves makes write/flush failures visible.
            val buffer = ByteArrayOutputStream()
            document.writeTo(buffer)
            if (buffer.size() == 0) throw IOException("PDF renderer returned no bytes.")
            buffer.writeTo(output)
            output.flush()
        } finally {
            page?.let(document::finishPage)
            document.close()
        }
    }
}
