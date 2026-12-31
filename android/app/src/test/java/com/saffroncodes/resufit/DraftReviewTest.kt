package com.saffroncodes.resufit

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Test

class DraftReviewTest {
    private val records = FictionalFixture.request.records
    private val draft = ResumeDraft(
        "Developer", listOf("F1"),
        "Built screens and automated checks.", listOf("F1", "F2"),
        listOf(Highlight(records[0].text, listOf("F1")), Highlight(records[1].text, listOf("F2")))
    )
    private val initial = DraftReview.start(draft, records)

    @Test fun allClaimsNeedApprovalAndEditsResetOnlyTheirOwnApproval() {
        val partial = initial.approve(0).approve(1).approve(2)
        assertNull(partial.finished())
        val approved = partial.approve(3)
        val edited = approved.edit(1, "Built Kotlin screens.", listOf("F1"))
        assertNull(edited.finished())
        assertEquals(listOf(true, false, true, true), edited.claims.map { it.approved })
        assertEquals(draft, approved.finished())
        assertEquals(draft.copy(summary = "Built Kotlin screens.", summarySourceIds = listOf("F1")),
            edited.approve(1).finished())
    }

    @Test fun incompleteAndOversizedEditsCannotBeApproved() {
        val empty = initial.edit(0, "  ", listOf("F1")).edit(1, draft.summary, emptyList())
        assertEquals("  ", empty.claims[0].text)
        assertTrue(empty.claims[1].sourceIds.isEmpty())
        assertFalse(empty.approve(0).approve(1).claims.any { it.approved })
        assertFalse(initial.edit(1, "a".repeat(2001), listOf("F1")).canApprove(1))
        assertFalse(initial.edit(2, "a".repeat(1001), listOf("F1")).canApprove(2))
        assertTrue(initial.edit(2, "a".repeat(1000), listOf("F1")).canApprove(2))
    }

    @Test fun onlyKnownSourcesCanBeApproved() {
        assertSame(initial, initial.edit(0, "Developer", listOf("F1", "X")))
        val unknown = DraftReview.start(draft.copy(summarySourceIds = listOf("X")), records)
        assertFalse(unknown.approve(1).claims[1].approved)
    }

    @Test fun removalPreservesApprovalAndProtectsRequiredFields() {
        val review = initial.approve(0).approve(1).approve(3).remove(2)
        assertEquals(draft.copy(highlights = draft.highlights.drop(1)), review.finished())
        assertSame(review, review.remove(0))
        assertSame(review, review.remove(1))
        assertSame(review, review.remove(3))
        assertEquals(draft.copy(highlights = emptyList()), review.remove(2).finished())
    }

    @Test fun citationsAreSnapshotsAndCitationOnlyEditsResetApproval() {
        val ids = mutableListOf("F1", "F2")
        val review = DraftReview.start(draft.copy(summarySourceIds = ids), records).approve(1)
        ids.removeAt(1)
        val edited = review.edit(1, draft.summary, ids)
        ids.clear()
        assertEquals(listOf("F1", "F2"), review.claims[1].sourceIds)
        assertEquals(listOf("F1"), edited.claims[1].sourceIds)
        assertFalse(edited.claims[1].approved)
    }
}
