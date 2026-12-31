package com.saruhan.ajanda.core

import kotlinx.serialization.json.Json
import org.junit.Assert.assertEquals
import org.junit.Test

class ListsTest {
    /** In the cases | is the cursor, [ and ] a selection, _ an indent and ~ the space after an outline's number. */
    private fun typed(case: String): Typed {
        val text = case.replace("_", "      ").replace('~', '\u00A0')
        val start = text.indexOfFirst { it == '|' || it == '[' }
        val end = if (text[start] == '|') start else text.indexOf(']') - 1
        return Typed(text.filterNot { it in "|[]" }, start, end)
    }

    private fun shown(typed: Typed) = StringBuilder(typed.text).apply {
        if (typed.start == typed.end) insert(typed.start, '|') else { insert(typed.end, ']'); insert(typed.start, '[') }
    }.toString().replace("      ", "_").replace('\u00A0', '~')

    private fun Typed.put(text: String) = Typed(this.text.replaceRange(start, end, text), start + text.length)

    @Test fun `lists follow what is typed`() {
        val cases = Json.decodeFromString<List<List<String>>>(javaClass.getResource("/lists.json")!!.readText())
        for ((action, before, after) in cases) {
            val was = typed(before)
            val now = when (action) {
                "bullet" -> was.toggleList(ListKind.BULLET)
                "number" -> was.toggleList(ListKind.NUMBER)
                "outline" -> was.toggleList(ListKind.OUTLINE)
                "in" -> was.shiftList(1)
                "out" -> was.shiftList(-1)
                "enter" -> was.put("\n").typedInList(was)
                "back" -> (if (was.start == was.end) was.copy(start = was.start - 1) else was).put("").typedInList(was)
                else -> was.put(action.removePrefix("paste:")).typedInList(was)
            }
            assertEquals("$action: $before", after, shown(now))
        }
    }

    @Test fun `long lists count on in letters and Roman numerals`() {
        var typed = Typed("1. a\n2. ", 8).shiftList(1)
        repeat(27) { typed = typed.put("x").let { x -> x.put("\n").typedInList(x) } }
        assertEquals(listOf("a", "z", "aa", "ab"), typed.text.lines().let { l -> listOf(1, 26, 27, 28).map { l[it].trim().substringBefore('.') } })
        typed = Typed("1. a\n      a. b\n      b. ", 25).shiftList(1)
        repeat(13) { typed = typed.put("x").let { x -> x.put("\n").typedInList(x) } }
        assertEquals("xiv", typed.text.lines().last().trim().substringBefore('.'))
    }
}
