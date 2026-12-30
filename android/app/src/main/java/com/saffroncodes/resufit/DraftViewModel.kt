package com.saffroncodes.resufit

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

internal data class DraftUiState(
    val loading: Boolean = false,
    val draft: ResumeDraft? = null,
    val error: String? = null
)

internal class DraftViewModel : ViewModel() {
    private val service: DraftService = HttpDraftService(BuildConfig.BACKEND_URL)
    private val mutableState = MutableStateFlow(DraftUiState())
    val state = mutableState.asStateFlow()

    fun generate() {
        if (mutableState.value.loading || !BuildConfig.DEBUG) return
        mutableState.value = DraftUiState(loading = true)
        viewModelScope.launch {
            try {
                mutableState.value = DraftUiState(draft = service.generate(FictionalFixture.request))
            } catch (error: CancellationException) {
                throw error
            } catch (error: Exception) {
                mutableState.value = DraftUiState(error = failureMessage(error))
            }
        }
    }
}
