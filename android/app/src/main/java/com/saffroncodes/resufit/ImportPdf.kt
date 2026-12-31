package com.saffroncodes.resufit

import android.content.ContentResolver
import android.graphics.pdf.PdfRenderer
import android.net.Uri
import android.os.Build

/** Local debug proof for small, trusted fictional PDFs. Call on an IO dispatcher. */
internal fun importPdf(resolver: ContentResolver, uri: Uri): List<CareerRecord> {
    check(Build.VERSION.SDK_INT >= 35)
    require(uri.scheme == ContentResolver.SCHEME_CONTENT)
    val descriptor = requireNotNull(resolver.openFileDescriptor(uri, "r"))
    return descriptor.use {
        require(descriptor.statSize in 1L..4_194_304L)
        PdfRenderer(descriptor).use { renderer ->
            require(renderer.pageCount in 1..4)
            val pages = List(renderer.pageCount) { index ->
                renderer.openPage(index).use { page ->
                    buildString {
                        for (part in page.textContents) {
                            val text = part.text
                            require(text.length < 24_000 - length)
                            appendLine(text)
                        }
                    }
                }
            }
            importedRecords(pages)
        }
    }
}
