package com.saffroncodes.resufit

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Assert.assertThrows
import org.junit.Test
import kotlinx.coroutines.runBlocking
import java.io.ByteArrayOutputStream
import java.net.HttpURLConnection
import java.net.SocketTimeoutException
import java.net.URL

class DraftClientTest {
    @Test fun requestContainsOnlyFictionalContractFields() {
        val body = JSONObject(DraftJson.request(FictionalFixture.request))
        assertEquals(setOf("job_description", "records"), body.keys().asSequence().toSet())
        assertEquals(2, body.getJSONArray("records").length())
        assertEquals("F1", body.getJSONArray("records").getJSONObject(0).getString("id"))
    }

    @Test fun responseParsesCitations() {
        val draft = DraftJson.response("""{"headline":"Android developer","headline_source_ids":["F1"],"summary":"Kotlin developer","summary_source_ids":["F1"],"highlights":[{"text":"Built screens","source_ids":["F1"]}]}""", setOf("F1"))
        assertEquals("Android developer", draft.headline)
        assertEquals(listOf("F1"), draft.headlineSourceIds)
        assertEquals(listOf("F1"), draft.summarySourceIds)
        assertEquals(listOf("F1"), draft.highlights.single().sourceIds)
    }

    @Test(expected = MalformedDraftException::class)
    fun unknownCitationIsRejected() {
        DraftJson.response("""{"headline":"Developer","headline_source_ids":["F1"],"summary":"Summary","summary_source_ids":["F1"],"highlights":[{"text":"Claim","source_ids":["X"]}]}""", setOf("F1"))
    }

    @Test(expected = MalformedDraftException::class)
    fun unknownSummaryCitationIsRejected() {
        DraftJson.response("""{"headline":"Developer","headline_source_ids":["F1"],"summary":"Summary","summary_source_ids":["X"],"highlights":[]}""", setOf("F1"))
    }

    @Test(expected = MalformedDraftException::class)
    fun malformedResponseIsRejected() {
        DraftJson.response("not json", setOf("F1"))
    }

    @Test fun blankClaimsAreRejected() {
        val valid = """{"headline":"Title","headline_source_ids":["F1"],"summary":"Summary","summary_source_ids":["F1"],"highlights":[{"text":"Claim","source_ids":["F1"]}]}"""
        for (text in listOf("Title", "Summary", "Claim")) {
            assertThrows(MalformedDraftException::class.java) {
                DraftJson.response(valid.replace(text, "  "), setOf("F1"))
            }
        }
    }

    @Test(expected = ProviderDraftException::class)
    fun providerDraftFailureIsDistinctFromConnectionFailure() {
        val connection = object : HttpURLConnection(URL("http://127.0.0.1:8765/")) {
            override fun connect() = Unit
            override fun disconnect() = Unit
            override fun usingProxy() = false
            override fun getOutputStream() = ByteArrayOutputStream()
            override fun getResponseCode() = 502
        }
        runBlocking {
            HttpDraftService("http://127.0.0.1:8765/") { connection }.generate(FictionalFixture.request)
        }
    }

    @Test fun timeoutsAndErrorsHaveSafeDisplayText() {
        val client = HttpDraftService("http://10.0.2.2:8765/")
        assertEquals(5_000, client.connectTimeoutMs)
        assertEquals(55_000, client.readTimeoutMs)
        assertTrue(failureMessage(SocketTimeoutException("private request data")).contains("timed out"))
        assertTrue(failureMessage(MalformedDraftException()).contains("unreadable"))
        assertTrue(failureMessage(BackendUnavailableException()).contains("retry"))
        assertTrue(!failureMessage(SocketTimeoutException("private request data")).contains("private request data"))
        assertEquals("Retry fictional draft", draftActionLabel(DraftUiState(error = "Error")))
    }

    @Test fun httpClientSetsTimeoutsAndSurfacesTimeout() = runBlocking {
        val connection = object : HttpURLConnection(URL("http://127.0.0.1:8765/")) {
            override fun connect() = Unit
            override fun disconnect() = Unit
            override fun usingProxy() = false
            override fun getOutputStream() = ByteArrayOutputStream()
            override fun getResponseCode(): Int = throw SocketTimeoutException("fictional private data")
        }
        val client = HttpDraftService("http://127.0.0.1:8765/") { connection }
        try {
            client.generate(FictionalFixture.request)
            throw AssertionError("Expected timeout")
        } catch (error: SocketTimeoutException) {
            assertEquals(5_000, connection.connectTimeout)
            assertEquals(55_000, connection.readTimeout)
            assertTrue(failureMessage(error).contains("timed out"))
        }
    }
}
