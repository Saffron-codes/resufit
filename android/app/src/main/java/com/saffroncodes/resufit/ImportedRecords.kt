package com.saffroncodes.resufit

/** Preserve source order and repeated lines. Reject partial imports instead of truncating. */
internal fun importedRecords(pages: List<String>): List<CareerRecord> = buildList {
    for (page in pages) {
        val previousSize = size
        for (line in page.lineSequence()) {
            val text = line.trim()
            if (text.isEmpty()) continue
            require(size < 20 && text.length <= 1_000)
            add(CareerRecord("P${size + 1}", "imported", text))
        }
        require(size > previousSize)
    }
    require(size >= 2)
}
