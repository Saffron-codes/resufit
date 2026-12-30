package com.saffroncodes.resufit.pdfoutputpoc

import android.app.Activity
import android.content.Intent
import android.os.Bundle
import android.os.SystemClock
import android.util.Log
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import java.io.File
import java.io.IOException
import java.io.OutputStream

/** Isolated research screen; uses only fixed fictional content. */
class MainActivity : Activity() {
    private lateinit var status: TextView
    private lateinit var exportButton: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        status = TextView(this).apply { textSize = 14f; text = "Preparing fictional PDF…" }
        exportButton = Button(this).apply {
            text = "Export fictional PDF"
            setOnClickListener { chooseDestination() }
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
                addView(TextView(this@MainActivity).apply {
                    text = "Native PDF output proof\nFixed fictional reviewed draft: Avery Müller, Élan Transit."
                    textSize = 18f
                })
                addView(exportButton)
                addView(Button(this@MainActivity).apply {
                    text = "Simulate export failure"
                    setOnClickListener { simulateFailure() }
                })
                addView(status)
            })
        })
        renderPrivateFixture()
    }

    private fun renderPrivateFixture() {
        Thread {
            val file = File(filesDir, "fictional_resume.pdf")
            val started = SystemClock.elapsedRealtimeNanos()
            val message = try {
                val pages = file.outputStream().use { NativePdfWriter().write(FictionalDraft.value, it) }
                val elapsedMs = (SystemClock.elapsedRealtimeNanos() - started) / 1_000_000
                Log.i("ResuFitPdfOutput", "Private fictional PDF: pages=$pages bytes=${file.length()} ms=$elapsedMs")
                "Private fictional PDF ready: $pages pages, ${file.length()} bytes, $elapsedMs ms. Export is optional."
            } catch (error: Exception) {
                file.delete()
                "PDF generation failed (${error.javaClass.simpleName}). You can retry export."
            }
            runOnUiThread { status.text = message }
        }.start()
    }

    private fun chooseDestination() {
        val intent = Intent(Intent.ACTION_CREATE_DOCUMENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "application/pdf"
            putExtra(Intent.EXTRA_TITLE, "fictional-resume.pdf")
        }
        startActivityForResult(intent, CREATE_PDF_REQUEST)
    }

    @Deprecated("Activity result is sufficient for this isolated proof")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode != CREATE_PDF_REQUEST || resultCode != RESULT_OK) return
        val uri = data?.data ?: run {
            status.text = "No destination was returned. Tap Export to retry."
            return
        }
        status.text = "Exporting fictional PDF…"
        Thread {
            val message = try {
                val pages = contentResolver.openOutputStream(uri, "wt")?.use {
                    NativePdfWriter().write(FictionalDraft.value, it)
                } ?: throw IOException("Document stream unavailable")
                "Export complete: $pages pages."
            } catch (error: Exception) {
                "Export failed (${error.javaClass.simpleName}). Draft remains available; tap Export to retry."
            }
            runOnUiThread { status.text = message }
        }.start()
    }

    private fun simulateFailure() {
        Thread {
            val writeFailure = object : OutputStream() {
                override fun write(value: Int) { throw IOException("fictional test failure") }
                override fun write(buffer: ByteArray, offset: Int, length: Int) {
                    throw IOException("fictional test failure")
                }
            }
            val flushFailure = object : OutputStream() {
                override fun write(value: Int) = Unit
                override fun write(buffer: ByteArray, offset: Int, length: Int) = Unit
                override fun flush() { throw IOException("fictional test failure") }
            }
            fun fails(sink: OutputStream): Boolean = try {
                NativePdfWriter().write(FictionalDraft.value, sink)
                false
            } catch (_: IOException) { true }
            val message = if (fails(writeFailure) && fails(flushFailure)) {
                "Export write and flush failures caught (simulated). Draft remains available; tap Export to retry."
            } else "Unexpected export success."
            runOnUiThread { status.text = message }
        }.start()
    }

    companion object {
        private const val CREATE_PDF_REQUEST = 1
    }
}
