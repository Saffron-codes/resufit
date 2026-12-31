package com.saffroncodes.resufit

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test

class ImportedRecordsTest {
    @Test
    fun keepsPageOrderAndSeparateCitationsForRepeatedLines() {
        val records = importedRecords(listOf("  Fictional Labs\r\n\nBuilt screens. ", "Built screens."))
        assertEquals(listOf("P1", "P2", "P3"), records.map { it.id })
        assertEquals(listOf("Fictional Labs", "Built screens.", "Built screens."), records.map { it.text })
    }

    @Test
    fun rejectsAnEmptyOrUnreadablePageEvenAfterReadableText() {
        assertThrows(IllegalArgumentException::class.java) { importedRecords(emptyList()) }
        assertThrows(IllegalArgumentException::class.java) { importedRecords(listOf("Only headline")) }
        assertThrows(IllegalArgumentException::class.java) { importedRecords(listOf("Fictional Labs\nSummary", " \n")) }
    }

    @Test
    fun rejectsOversizeInputWithoutTruncating() {
        val lines = List(20) { "a".repeat(1_000) }.joinToString("\n")
        assertEquals(20, importedRecords(listOf(lines)).size)
        assertThrows(IllegalArgumentException::class.java) { importedRecords(listOf(lines, "extra")) }
        assertThrows(IllegalArgumentException::class.java) { importedRecords(listOf("Name", "a".repeat(1_001))) }
    }
}
