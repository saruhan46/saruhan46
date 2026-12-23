package com.saruhan.ajanda.core

import org.junit.Assert.*
import org.junit.Test
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.YearMonth
import kotlin.math.abs

class MapEditorTest {
    private val root = MapNode(id = "r", mapId = "m", parentId = null, text = "Kök")
    private fun editor() = MapEditor(listOf(root)) { NodeSize(120f, 44f) }

    private fun assertNoOverlap(editor: MapEditor) {
        val placed = editor.placed()
        for (a in placed) for (b in placed) if (a.node.id < b.node.id) assertFalse(
            "${a.node.id} / ${b.node.id}",
            abs(a.x - b.x) < (a.size.width + b.size.width) / 2 && abs(a.y - b.y) < (a.size.height + b.size.height) / 2,
        )
    }

    @Test fun `new branches never overlap`() {
        val e = editor()
        repeat(6) { val c = e.addChild("r"); repeat(4) { e.addChild(c) } }
        assertEquals(31, e.placed().size)
        assertNoOverlap(e)
    }

    @Test fun `branches alternate sides and children stay on their side`() {
        val e = editor()
        val right = e.addChild("r"); val left = e.addChild("r")
        assertTrue(e.node(right)!!.x > 0); assertTrue(e.node(left)!!.x < 0)
        assertTrue(e.node(e.addChild(e.addChild(left)))!!.x < 0)
    }

    @Test fun `collapse hides descendants and adding a child reopens`() {
        val e = editor()
        val a = e.addChild("r"); e.addChild(e.addChild(a))
        e.toggle(a)
        assertEquals(setOf("r", a), e.placed().map { it.node.id }.toSet())
        e.addChild(a)
        assertEquals(5, e.placed().size)
    }

    @Test fun `delete removes subtree but never the root, and undo restores`() {
        val e = editor()
        val a = e.addChild("r"); e.addChild(a)
        e.delete("r"); assertEquals(3, e.nodes.size)
        e.delete(a); assertEquals(1, e.nodes.size)
        e.undo(); assertEquals(3, e.nodes.size)
        e.redo(); assertEquals(1, e.nodes.size)
    }

    @Test fun `moving a branch moves its children`() {
        val e = editor()
        val a = e.addChild("r"); val b = e.addChild(a)
        val before = e.placed().first { it.node.id == b }
        e.moveBy(a, 30f, -10f)
        val after = e.placed().first { it.node.id == b }
        assertEquals(before.x + 30, after.x, .01f); assertEquals(before.y - 10, after.y, .01f)
    }

    @Test fun `link survives undo so a task is never duplicated`() {
        val e = editor()
        val a = e.addChild("r"); e.setText(a, "Teklif")
        e.setLink(a, "task1", null)
        e.undo()
        assertEquals("task1", e.node(a)!!.taskId)
        e.redo()
        assertEquals("task1", e.node(a)!!.taskId)
    }

    @Test fun `a long name grows away from the parent, and naming a new branch is one undo step`() {
        val e = MapEditor(listOf(root)) { NodeSize(60f + it.text.length * 8, 44f) }
        e.addChild("r")
        val left = e.addChild("r")
        fun gap() = e.placed().let { p -> p.first { it.node.id == "r" }.left - p.first { it.node.id == left }.right }
        val before = gap()
        e.setText(left, "çok uzun bir dal adı", amend = true)
        assertEquals(before, gap(), .01f)
        e.undo()
        assertEquals(2, e.nodes.size)
    }

    @Test fun `an untouched map stays balanced, a rearranged one keeps its places`() {
        val e = editor()
        val a = e.addChild("r"); e.addChild("r"); val b = e.addChild("r")
        assertEquals(-e.node(a)!!.y, e.node(b)!!.y, .01f)
        e.moveBy(a, 200f, 5f)
        val place = e.node(a)!!
        e.addChild("r"); e.addChild(a); e.delete(b)
        assertEquals(place.x to place.y, e.node(a)!!.x to e.node(a)!!.y)
    }

    @Test fun `tidy leaves no overlaps`() {
        val e = editor()
        repeat(5) { val c = e.addChild("r"); repeat(it) { k -> val d = e.addChild(c); repeat(k) { e.addChild(d) } } }
        e.nodes.drop(1).forEach { e.moveBy(it.id, 13f, -40f) }
        e.tidy()
        assertNoOverlap(e)
    }
}

class InkTest {
    private val line = listOf(InkPoint(0f, 0f, .2f), InkPoint(100f, 0f, .9f))
    private fun stroke(n: Long) = Stroke(id = "s$n", pageId = "p", position = n, color = 0, width = 2f, points = encodePoints(line))

    @Test fun `points survive encoding`() = assertEquals(line, decodePoints(encodePoints(line)))

    @Test fun `eraser hits between points only within radius`() {
        assertTrue(hitsStroke(line, 50f, 5f, 6f))
        assertFalse(hitsStroke(line, 50f, 9f, 6f))
        assertTrue(hitsStroke(line.take(1), 3f, 0f, 6f))
    }

    @Test fun `undoing an erase puts strokes back in order`() {
        val all = listOf(stroke(1), stroke(2), stroke(3))
        val history = InkHistory()
        val erase = InkChange(removed = listOf(all[1]))
        history.record(erase)
        val erased = erase.applyTo(all)
        assertEquals(2, erased.size)
        assertEquals(all, history.undo()!!.applyTo(erased))
        assertEquals(erased, history.redo()!!.applyTo(all))
    }
}

class DatesTest {
    @Test fun `month grid is whole weeks from Monday`() {
        val grid = monthGrid(YearMonth.of(2026, 12))
        assertEquals(DayOfWeek.MONDAY, grid.first().dayOfWeek)
        assertEquals(0, grid.size % 7)
        assertTrue(LocalDate.of(2026, 12, 31) in grid)
    }

    @Test fun `dates read in Turkish`() {
        assertEquals("23 Aralık Çarşamba", LocalDate.of(2026, 12, 23).long())
        assertEquals("Aralık 2026", YearMonth.of(2026, 12).label())
        assertEquals("09:05", minuteLabel(545))
    }
}
