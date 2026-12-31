package com.saffroncodes.resufit

internal data class DraftUiState(
    val loading: Boolean = false,
    val records: List<CareerRecord> = emptyList(),
    val review: DraftReview? = null,
    val error: String? = null,
    val message: String? = null
)

internal fun draftActionLabel(state: DraftUiState): String =
    if (state.error != null) "Retry fictional draft" else "Generate fictional draft"
