package com.saffroncodes.resufit

import org.json.JSONArray
import org.json.JSONException
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.net.HttpURLConnection
import java.net.SocketTimeoutException
import java.net.URL

internal data class CareerRecord(val id: String, val category: String, val text: String)
internal data class DraftRequest(val jobDescription: String, val records: List<CareerRecord>)
internal data class Highlight(val text: String, val sourceIds: List<String>)
internal data class ResumeDraft(
    val headline: String,
    val headlineSourceIds: List<String>,
    val summary: String,
    val summarySourceIds: List<String>,
    val highlights: List<Highlight>
)

internal object FictionalFixture {
    val request = DraftRequest(
        jobDescription = "Example Studio seeks an Android developer to build accessible Kotlin screens and improve app quality.",
        records = listOf(
            CareerRecord("F1", "experience", "Built accessible Android screens with Kotlin at Fictional Works."),
            CareerRecord("F2", "project", "Created automated UI checks for a fictional transit app.")
        )
    )
}

internal object DraftJson {
    fun request(request: DraftRequest): String = JSONObject().apply {
        put("job_description", request.jobDescription)
        put("records", JSONArray().apply {
            request.records.forEach { record ->
                put(JSONObject().apply {
                    put("id", record.id)
                    put("category", record.category)
                    put("text", record.text)
                })
            }
        })
    }.toString()

    fun response(body: String, allowedIds: Set<String>): ResumeDraft {
        try {
            val root = JSONObject(body)
            if (root.length() != 5 || !root.has("headline") || !root.has("headline_source_ids") ||
                !root.has("summary") || !root.has("summary_source_ids") || !root.has("highlights")) {
                throw MalformedDraftException()
            }
            if (root.get("headline") !is String || root.get("summary") !is String) throw MalformedDraftException()
            val headline = root.getString("headline")
            val summary = root.getString("summary")
            if (headline.isBlank() || summary.isBlank() || headline.length > 2_000 || summary.length > 2_000) {
                throw MalformedDraftException()
            }
            val headlineIds = sourceIds(root.getJSONArray("headline_source_ids"), allowedIds)
            val summaryIds = sourceIds(root.getJSONArray("summary_source_ids"), allowedIds)
            val array = root.getJSONArray("highlights")
            if (array.length() > 20) throw MalformedDraftException()
            val highlights = (0 until array.length()).map { index ->
                val item = array.getJSONObject(index)
                if (item.length() != 2 || !item.has("text") || !item.has("source_ids")) throw MalformedDraftException()
                if (item.get("text") !is String) throw MalformedDraftException()
                val text = item.getString("text")
                if (text.isBlank() || text.length > 1_000) throw MalformedDraftException()
                Highlight(text, sourceIds(item.getJSONArray("source_ids"), allowedIds))
            }
            return ResumeDraft(headline, headlineIds, summary, summaryIds, highlights)
        } catch (_: JSONException) {
            throw MalformedDraftException()
        }
    }

    private fun sourceIds(ids: JSONArray, allowedIds: Set<String>): List<String> {
        if (ids.length() == 0) throw MalformedDraftException()
        return (0 until ids.length()).map { index ->
            if (ids.get(index) !is String) throw MalformedDraftException()
            ids.getString(index).also { if (it !in allowedIds) throw MalformedDraftException() }
        }
    }
}

internal class MalformedDraftException : IOException()
internal class ProviderDraftException : IOException()
internal class BackendUnavailableException : IOException()

internal interface DraftService {
    suspend fun generate(request: DraftRequest): ResumeDraft
}

internal class HttpDraftService(
    private val baseUrl: String,
    private val openConnection: (URL) -> HttpURLConnection = { it.openConnection() as HttpURLConnection }
) : DraftService {
    internal val connectTimeoutMs = 5_000
    internal val readTimeoutMs = 55_000 // Backend provider timeout is 45 seconds.

    override suspend fun generate(request: DraftRequest): ResumeDraft = kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
        val connection = openConnection(URL(baseUrl.trimEnd('/') + "/v1/resumes/draft"))
        try {
            connection.requestMethod = "POST"
            connection.connectTimeout = connectTimeoutMs
            connection.readTimeout = readTimeoutMs
            connection.doOutput = true
            connection.setRequestProperty("Content-Type", "application/json; charset=utf-8")
            connection.setRequestProperty("Accept", "application/json")
            connection.outputStream.use { it.write(DraftJson.request(request).toByteArray(Charsets.UTF_8)) }
            when (connection.responseCode) {
                200 -> Unit
                502 -> throw ProviderDraftException()
                else -> throw BackendUnavailableException()
            }
            val bytes = connection.inputStream.use { input ->
                val output = ByteArrayOutputStream()
                val buffer = ByteArray(8192)
                while (true) {
                    val count = input.read(buffer)
                    if (count < 0) break
                    if (output.size() + count > 131_072) throw MalformedDraftException()
                    output.write(buffer, 0, count)
                }
                output.toByteArray()
            }
            if (bytes.size > 131_072) throw MalformedDraftException()
            DraftJson.response(bytes.toString(Charsets.UTF_8), request.records.map { it.id }.toSet())
        } finally {
            connection.disconnect()
        }
    }
}

internal fun failureMessage(error: Throwable): String = when (error) {
    is MalformedDraftException -> "The backend returned an unreadable draft. Check the backend and retry."
    is ProviderDraftException -> "The provider could not supply a usable draft. Please retry."
    is SocketTimeoutException -> "The request timed out. Check the backend and retry."
    else -> "The draft could not be generated. Check the backend and retry."
}
