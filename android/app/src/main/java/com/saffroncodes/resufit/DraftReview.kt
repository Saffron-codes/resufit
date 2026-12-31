package com.saffroncodes.resufit

import java.util.Collections

internal data class Claim(
    val text: String,
    val sourceIds: List<String>,
    val approved: Boolean = false
)

private fun List<String>.snapshot(): List<String> = Collections.unmodifiableList(toList())

/** Headline, summary, then highlights. Approval belongs to a specific text and citation list. */
internal class DraftReview private constructor(
    items: List<Claim>,
    private val allowedIds: Set<String>
) {
    val claims: List<Claim> = Collections.unmodifiableList(items)

    companion object {
        fun start(draft: ResumeDraft, records: List<CareerRecord>): DraftReview {
            val claims = listOf(
                Claim(draft.headline, draft.headlineSourceIds.snapshot()),
                Claim(draft.summary, draft.summarySourceIds.snapshot())
            ) + draft.highlights.map { Claim(it.text, it.sourceIds.snapshot()) }
            return DraftReview(claims, records.map { it.id }.toSet())
        }
    }

    fun edit(index: Int, text: String, sourceIds: List<String>): DraftReview {
        if (index !in claims.indices || sourceIds.any { it !in allowedIds }) return this
        return replace(index, Claim(text, sourceIds.snapshot()))
    }

    fun canApprove(index: Int): Boolean {
        val claim = claims.getOrNull(index) ?: return false
        val limit = if (index < 2) 2_000 else 1_000
        return claim.text.isNotBlank() && claim.text.length <= limit &&
            claim.sourceIds.isNotEmpty() && claim.sourceIds.all { it in allowedIds }
    }

    fun approve(index: Int): DraftReview {
        if (!canApprove(index)) return this
        return replace(index, claims[index].copy(approved = true))
    }

    private fun replace(index: Int, claim: Claim): DraftReview =
        DraftReview(claims.toMutableList().apply { this[index] = claim }, allowedIds)

    fun remove(index: Int): DraftReview {
        if (index !in 2 until claims.size) return this
        return DraftReview(claims.toMutableList().apply { removeAt(index) }, allowedIds)
    }

    fun finished(): ResumeDraft? {
        if (!claims.all { it.approved }) return null
        return ResumeDraft(
            claims[0].text, claims[0].sourceIds,
            claims[1].text, claims[1].sourceIds,
            claims.drop(2).map { Highlight(it.text, it.sourceIds) }
        )
    }
}

/** Positional fixture format only. Every imported line still needs review. */
internal fun localDraft(records: List<CareerRecord>): ResumeDraft {
    require(records.size in 2..20)
    return ResumeDraft(
        records[0].text, listOf(records[0].id),
        records[1].text, listOf(records[1].id),
        records.drop(2).map { Highlight(it.text, listOf(it.id)) }
    )
}
