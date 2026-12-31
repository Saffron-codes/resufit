package com.saffroncodes.resufit

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class LocalReviewTest {
    @Test fun localLinesStaySeparateFromBackendAndRequireReview() {
        val records = importedRecords(listOf("Fictional Engineer\nTested apps.\nBuilt UI checks."))
        val review = DraftReview.start(localDraft(records), records)
        assertEquals(listOf("P1", "P2", "P3"), review.claims.flatMap { it.sourceIds })
        val approved = review.approve(0).approve(1).approve(2)
        val revised = approved.edit(1, "Tested apps and built UI checks.", listOf("P2", "P3"))
        assertNull(revised.finished())
        val result = requireNotNull(revised.remove(2).approve(1).finished())
        assertEquals("Tested apps and built UI checks.", result.summary)
        assertEquals(listOf("P2", "P3"), result.summarySourceIds)
        assertEquals(emptyList<Highlight>(), result.highlights)
        assertEquals(listOf("F1", "F2"), FictionalFixture.request.records.map { it.id })
    }
}
