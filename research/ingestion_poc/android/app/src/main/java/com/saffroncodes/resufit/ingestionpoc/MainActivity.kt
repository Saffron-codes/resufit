package com.saffroncodes.resufit.ingestionpoc

import android.app.Activity
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Color
import android.graphics.pdf.PdfRenderer
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.ParcelFileDescriptor
import android.os.SystemClock
import android.util.Log
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.TextRecognizer
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import com.tom_roush.pdfbox.android.PDFBoxResourceLoader
import com.tom_roush.pdfbox.pdmodel.PDDocument
import com.tom_roush.pdfbox.text.PDFTextStripper
import java.io.File

/** Isolated research app. Its assets are generated fictional files only. */
class MainActivity : Activity() {
    private val fixtures = listOf("one_column.pdf", "two_column.pdf", "image_only.pdf", "invalid.pdf")
    private lateinit var selectedOutput: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        selectedOutput = TextView(this).apply {
            text = "Choose a PDF to check content-URI extraction. Extracted text stays on this screen."
            textSize = 14f
        }
        val output = TextView(this).apply {
            text = "Running fictional PDF extraction checks…"
            textSize = 14f
            setPadding(24, 24, 24, 24)
        }
        val ocrOutput = TextView(this).apply {
            text = "Running bundled OCR on the fictional image-only PDF…"
            textSize = 14f
            setPadding(24, 24, 24, 24)
        }
        setContentView(ScrollView(this).apply {
            setOnApplyWindowInsetsListener { view, insets ->
                @Suppress("DEPRECATION")
                view.setPadding(0, insets.systemWindowInsetTop, 0, insets.systemWindowInsetBottom)
                insets
            }
            addView(LinearLayout(this@MainActivity).apply {
                orientation = LinearLayout.VERTICAL
                setPadding(24, 24, 24, 24)
                addView(Button(this@MainActivity).apply {
                    text = "Choose PDF"
                    setOnClickListener { choosePdf() }
                })
                addView(selectedOutput)
                addView(ocrOutput)
                addView(output)
            })
        })
        Thread {
            PDFBoxResourceLoader.init(applicationContext)
            val report = buildString {
                appendLine("ResuFit PDF ingestion POC")
                appendLine("API ${Build.VERSION.SDK_INT}; all files fictional")
                appendLine("Times include file load; heap is a rough before/after delta.")
                appendLine()
                for (name in fixtures) {
                    appendLine(name)
                    val file = File(cacheDir, name)
                    assets.open(name).use { input -> file.outputStream().use(input::copyTo) }
                    appendLine(pdfBoxResult(file, sortByPosition = false))
                    appendLine(pdfBoxResult(file, sortByPosition = true))
                    if (Build.VERSION.SDK_INT >= 35) {
                        appendLine(frameworkResult(file))
                    } else {
                        appendLine("framework text: unavailable before API 35")
                    }
                    appendLine()
                    file.delete()
                }
            }
            report.lineSequence().forEach { line -> Log.i("ResuFitIngestion", line) }
            runOnUiThread { output.text = report }
        }.start()
        runFictionalOcr(ocrOutput)
    }

    private fun choosePdf() {
        val intent = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "application/pdf"
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        startActivityForResult(intent, PICK_PDF_REQUEST)
    }

    @Deprecated("Activity result callback is sufficient for this isolated proof without another dependency")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode != PICK_PDF_REQUEST || resultCode != RESULT_OK) return
        val uri = data?.data ?: run {
            selectedOutput.text = "The picker returned no document."
            return
        }
        selectedOutput.text = "Reading selected PDF…"
        Thread {
            PDFBoxResourceLoader.init(applicationContext)
            val report = selectedPdfReport(uri)
            runOnUiThread { selectedOutput.text = report }
        }.start()
    }

    private fun selectedPdfReport(uri: Uri): String {
        val pdfBox = try {
            contentResolver.openInputStream(uri)?.use { input ->
                PDDocument.load(input).use { document ->
                    val extracted = PDFTextStripper().apply { sortByPosition = true }.getText(document)
                    "PDFBox: ${document.numberOfPages} pages, ${extracted.trim().length} characters\n" +
                        "Extracted text (first 12,000 characters):\n${extracted.take(12_000)}"
                }
            } ?: "PDFBox: document stream unavailable"
        } catch (error: Exception) {
            "PDFBox: ${error.javaClass.simpleName}: ${error.message.orEmpty().take(160)}"
        }
        val framework = if (Build.VERSION.SDK_INT < 35) {
            "Framework text: unavailable before API 35"
        } else {
            try {
                contentResolver.openFileDescriptor(uri, "r")?.use { descriptor ->
                    PdfRenderer(descriptor).use { renderer ->
                        val text = buildString {
                            for (pageNumber in 0 until renderer.pageCount) {
                                renderer.openPage(pageNumber).use { page ->
                                    page.textContents.forEach { append(it.text).append('\n') }
                                }
                            }
                        }
                        "Framework text: ${renderer.pageCount} pages, ${text.trim().length} characters"
                    }
                } ?: "Framework text: document descriptor unavailable"
            } catch (error: Exception) {
                "Framework text: ${error.javaClass.simpleName}: ${error.message.orEmpty().take(160)}"
            }
        }
        return "$framework\n\n$pdfBox"
    }

    companion object {
        private const val PICK_PDF_REQUEST = 1
    }

    private fun pdfBoxResult(file: File, sortByPosition: Boolean): String {
        val started = SystemClock.elapsedRealtimeNanos()
        val before = usedHeap()
        return try {
            PDDocument.load(file).use { document ->
                val stripper = PDFTextStripper().apply { this.sortByPosition = sortByPosition }
                val text = stripper.getText(document)
                val elapsed = (SystemClock.elapsedRealtimeNanos() - started) / 1_000_000
                "PDFBox sort=$sortByPosition: pages=${document.numberOfPages}, " +
                    "chars=${text.trim().length}, " +
                    "allPhrases=${phraseCheck(file.name, text)}, " +
                    "logicalOrder=${logicalOrder(file.name, text)}, " +
                    "ms=$elapsed, heapDeltaKb=${(usedHeap() - before) / 1024}"
            }
        } catch (error: Exception) {
            "PDFBox sort=$sortByPosition: ${error.javaClass.simpleName}"
        }
    }

    private fun frameworkResult(file: File): String {
        if (Build.VERSION.SDK_INT < 35) return "framework text: unavailable"
        val started = SystemClock.elapsedRealtimeNanos()
        val before = usedHeap()
        return try {
            ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY).use { descriptor ->
                PdfRenderer(descriptor).use { renderer ->
                    val text = buildString {
                        for (pageNumber in 0 until renderer.pageCount) {
                            renderer.openPage(pageNumber).use { page ->
                                page.textContents.forEach { append(it.text).append('\n') }
                            }
                        }
                    }
                    val elapsed = (SystemClock.elapsedRealtimeNanos() - started) / 1_000_000
                    "framework text: pages=${renderer.pageCount}, " +
                        "chars=${text.trim().length}, " +
                        "allPhrases=${phraseCheck(file.name, text)}, " +
                        "logicalOrder=${logicalOrder(file.name, text)}, " +
                        "ms=$elapsed, heapDeltaKb=${(usedHeap() - before) / 1024}"
                }
            }
        } catch (error: Exception) {
            "framework text: ${error.javaClass.simpleName}"
        }
    }

    private fun usedHeap(): Long = Runtime.getRuntime().run { totalMemory() - freeMemory() }

    private fun runFictionalOcr(output: TextView) {
        Thread {
            val started = SystemClock.elapsedRealtimeNanos()
            val before = usedHeap()
            val file = File(cacheDir, "image_only_ocr.pdf")
            var bitmap: Bitmap? = null
            var recognizer: TextRecognizer? = null
            try {
                assets.open("image_only.pdf").use { input -> file.outputStream().use(input::copyTo) }
                bitmap = ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY).use { descriptor ->
                    PdfRenderer(descriptor).use { renderer ->
                        renderer.openPage(0).use { page ->
                            Bitmap.createBitmap(page.width * 2, page.height * 2, Bitmap.Config.ARGB_8888).also { image ->
                                image.eraseColor(Color.WHITE)
                                page.render(image, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
                            }
                        }
                    }
                }
                val rendered = checkNotNull(bitmap)
                val renderMs = (SystemClock.elapsedRealtimeNanos() - started) / 1_000_000
                val created = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
                recognizer = created
                val ocrStarted = SystemClock.elapsedRealtimeNanos()
                created.process(InputImage.fromBitmap(rendered, 0))
                    .addOnSuccessListener { result ->
                        val ocrMs = (SystemClock.elapsedRealtimeNanos() - ocrStarted) / 1_000_000
                        val expected = listOf("Avery Morgan", "Android Engineer", "Kotlin", "Jetpack Compose")
                        val found = expected.count { result.text.contains(it, ignoreCase = true) }
                        val report = "Bundled OCR: phrases=$found/${expected.size}, chars=${result.text.trim().length}, " +
                            "renderMs=$renderMs, ocrMs=$ocrMs, totalMs=${(SystemClock.elapsedRealtimeNanos() - started) / 1_000_000}, " +
                            "heapDeltaKb=${(usedHeap() - before) / 1024}, bitmap=${rendered.width}x${rendered.height}\n" +
                            "Fictional recognized text:\n${result.text.take(1_000)}"
                        output.text = report
                        Log.i("ResuFitIngestion", report.lineSequence().first())
                    }
                    .addOnFailureListener { error ->
                        val report = "Bundled OCR: ${error.javaClass.simpleName}"
                        output.text = report
                        Log.i("ResuFitIngestion", report)
                    }
                    .addOnCompleteListener {
                        created.close()
                        rendered.recycle()
                    }
            } catch (error: Exception) {
                recognizer?.close()
                bitmap?.recycle()
                val report = "Bundled OCR: ${error.javaClass.simpleName}"
                Log.i("ResuFitIngestion", report)
                runOnUiThread { output.text = report }
            } finally {
                file.delete()
            }
        }.start()
    }

    private fun phraseCheck(name: String, text: String): String {
        val expected = phrases(name)
        return if (expected.isEmpty()) "n/a" else expected.all(text::contains).toString()
    }

    private fun phrases(name: String): List<String> = when (name) {
        "one_column.pdf" -> listOf("Avery Morgan", "Northstar Labs", "Jetpack Compose", "Trail Notes")
        "two_column.pdf" -> listOf("EXPERIENCE", "Mobile Engineer", "Northstar Labs", "SKILLS", "Kotlin", "Jetpack Compose")
        else -> emptyList()
    }

    private fun logicalOrder(name: String, text: String): String {
        if (name != "two_column.pdf") return "n/a"
        val positions = phrases(name).map(text::indexOf)
        return if (positions.any { it < 0 }) "missing text"
        else positions.zipWithNext().all { (left, right) -> left < right }.toString()
    }
}
