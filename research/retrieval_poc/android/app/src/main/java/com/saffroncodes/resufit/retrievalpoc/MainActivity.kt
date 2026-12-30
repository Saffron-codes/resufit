package com.saffroncodes.resufit.retrievalpoc

import android.app.Activity
import android.os.Build
import android.os.Bundle
import android.os.SystemClock
import android.util.Log
import android.widget.TextView
import com.google.mediapipe.tasks.core.BaseOptions
import com.google.mediapipe.tasks.text.textembedder.TextEmbedder
import org.json.JSONArray
import org.json.JSONObject

/** Isolated research app. Assets and exported vectors contain fictional records only. */
class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val output = TextView(this).apply {
            text = "Generating fictional on-device embeddings…"
            textSize = 16f
            setPadding(24, 24, 24, 24)
            setOnApplyWindowInsetsListener { view, insets ->
                @Suppress("DEPRECATION")
                view.setPadding(24, insets.systemWindowInsetTop + 24, 24, insets.systemWindowInsetBottom + 24)
                insets
            }
        }
        setContentView(output)
        Thread {
            val message = try {
                generateVectors()
            } catch (error: Exception) {
                "Embedding failed: ${error.javaClass.simpleName}: ${error.message.orEmpty().take(160)}"
            }
            Log.i("ResuFitRetrieval", message)
            runOnUiThread { output.text = message }
        }.start()
    }

    private fun generateVectors(): String {
        val corpus = assets.open("corpus.json").bufferedReader().use { JSONObject(it.readText()) }
        val beforeHeap = usedHeap()
        val started = SystemClock.elapsedRealtimeNanos()
        val options = TextEmbedder.TextEmbedderOptions.builder()
            .setBaseOptions(BaseOptions.builder().setModelAssetPath("universal_sentence_encoder.tflite").build())
            .build()
        val embedder = TextEmbedder.createFromOptions(this, options)
        val initMs = millisSince(started)
        try {
            val records = JSONObject()
            val jobs = JSONObject()
            var dimension = 0
            val indexStarted = SystemClock.elapsedRealtimeNanos()
            val recordList = corpus.getJSONArray("records")
            for (index in 0 until recordList.length()) {
                val record = recordList.getJSONObject(index)
                val embedding = embedder.embed(record.getString("text")).embeddingResult().embeddings()
                    .first { it.headName().orElse("") == "response_encoding" }
                dimension = embedding.floatEmbedding().size
                records.put(record.getString("id"), vectorJson(embedding.floatEmbedding()))
            }
            val indexMs = millisSince(indexStarted)
            val queryStarted = SystemClock.elapsedRealtimeNanos()
            val jobList = corpus.getJSONArray("jobs")
            for (index in 0 until jobList.length()) {
                val job = jobList.getJSONObject(index)
                val embedding = embedder.embed(job.getString("query")).embeddingResult().embeddings()
                    .first { it.headName().orElse("") == "response_encoding" }
                jobs.put(job.getString("id"), vectorJson(embedding.floatEmbedding()))
            }
            val queryMs = millisSince(queryStarted)
            val result = JSONObject()
                .put("api", Build.VERSION.SDK_INT)
                .put("model", "MediaPipe Universal Sentence Encoder, same-head similarity")
                .put("record_head", "response_encoding")
                .put("query_head", "response_encoding")
                .put("dimension", dimension)
                .put("init_ms", initMs)
                .put("index_ms", indexMs)
                .put("query_ms", queryMs)
                .put("heap_delta_kb", (usedHeap() - beforeHeap) / 1024)
                .put("records", records)
                .put("jobs", jobs)
            val file = getFileStreamPath("retrieval_vectors.json")
            file.writeText(result.toString())
            return "API ${Build.VERSION.SDK_INT}; fictional records only\n" +
                "Model init: $initMs ms; ${recordList.length()} records: $indexMs ms; " +
                "${jobList.length()} jobs: $queryMs ms\n" +
                "Vector dimension: $dimension; same response head for records and jobs\n" +
                "Heap delta: ${(usedHeap() - beforeHeap) / 1024} KiB (not peak)\n" +
                "Saved vectors to app-private retrieval_vectors.json"
        } finally {
            embedder.close()
        }
    }

    private fun vectorJson(values: FloatArray): JSONArray = JSONArray().apply {
        values.forEach { put(it.toDouble()) }
    }

    private fun millisSince(started: Long): Long = (SystemClock.elapsedRealtimeNanos() - started) / 1_000_000

    private fun usedHeap(): Long = Runtime.getRuntime().run { totalMemory() - freeMemory() }
}
