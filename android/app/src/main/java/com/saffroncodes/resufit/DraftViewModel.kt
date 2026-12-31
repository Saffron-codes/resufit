package com.saffroncodes.resufit

import android.content.ContentResolver
import android.net.Uri
import android.os.Build
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

internal class DraftViewModel : ViewModel() {
    private val service: DraftService = HttpDraftService(BuildConfig.BACKEND_URL)
    private val mutableState = MutableStateFlow(DraftUiState())
    val state = mutableState.asStateFlow()

    private fun runTask(
        progress: String,
        failure: (Exception) -> String,
        task: suspend (DraftUiState) -> DraftUiState
    ) {
        val before = state.value
        if (before.loading || !BuildConfig.DEBUG) return
        mutableState.value = before.copy(loading = true, message = progress, error = null)
        viewModelScope.launch {
            mutableState.value = try {
                task(before)
            } catch (error: CancellationException) {
                throw error
            } catch (error: Exception) {
                before.copy(error = failure(error), message = null)
            }
        }
    }

    fun generate() {
        if (state.value.review != null) return
        runTask("Generating fictional draft…", ::failureMessage) {
            val request = FictionalFixture.request
            val draft = service.generate(request)
            DraftUiState(records = request.records, review = DraftReview.start(draft, request.records))
        }
    }

    fun load(resolver: ContentResolver, uri: Uri) {
        if (state.value.review != null || Build.VERSION.SDK_INT < 35) return
        runTask("Reading PDF…", { "Cannot import this PDF. Try a smaller, single-column text PDF." }) {
            val records = withContext(Dispatchers.IO) { importPdf(resolver, uri) }
            DraftUiState(
                records = records,
                review = DraftReview.start(localDraft(records), records),
                message = "Check line order and wording against the original PDF."
            )
        }
    }

    fun update(review: DraftReview?) {
        val current = state.value
        if (current.loading) return
        mutableState.value = if (review == null) DraftUiState()
            else current.copy(review = review, message = null, error = null)
    }

    fun save(resolver: ContentResolver, uri: Uri) {
        val draft = state.value.review?.finished() ?: return
        runTask("Exporting PDF…", {
            if (it is IllegalArgumentException) "Try shortening the text. Each block must fit on one page."
            else "Could not write the PDF. Choose a writable destination and retry."
        }) { before ->
            withContext(Dispatchers.IO) {
                requireNotNull(resolver.openOutputStream(uri, "wt")).use { ReviewedPdf.write(draft, it) }
            }
            before.copy(message = "Reviewed PDF exported.", error = null)
        }
    }
}
