package com.saruhan.ajanda.core

import java.nio.ByteBuffer
import java.util.Base64
import kotlin.math.hypot

data class InkPoint(val x: Float, val y: Float, val pressure: Float = 0.5f)

fun encodePoints(points: List<InkPoint>): String {
    val buffer = ByteBuffer.allocate(points.size * 12)
    points.forEach { buffer.putFloat(it.x).putFloat(it.y).putFloat(it.pressure) }
    return Base64.getEncoder().encodeToString(buffer.array())
}

fun decodePoints(encoded: String): List<InkPoint> {
    val buffer = ByteBuffer.wrap(Base64.getDecoder().decode(encoded))
    return List(buffer.remaining() / 12) { InkPoint(buffer.float, buffer.float, buffer.float) }
}

/** Whether a round eraser of [radius] at ([x], [y]) touches the line through [points]. */
fun hitsStroke(points: List<InkPoint>, x: Float, y: Float, radius: Float): Boolean {
    if (points.size == 1) return hypot(points[0].x - x, points[0].y - y) <= radius
    return points.zipWithNext().any { (a, b) ->
        val dx = b.x - a.x
        val dy = b.y - a.y
        val length2 = dx * dx + dy * dy
        val t = if (length2 == 0f) 0f else (((x - a.x) * dx + (y - a.y) * dy) / length2).coerceIn(0f, 1f)
        hypot(a.x + t * dx - x, a.y + t * dy - y) <= radius
    }
}

fun widthAt(point: InkPoint, width: Float): Float = width * (0.45f + 1.1f * point.pressure.coerceIn(0f, 1f))

/** One reversible change to a page's ink. */
data class InkChange(val added: List<Stroke> = emptyList(), val removed: List<Stroke> = emptyList()) {
    fun inverse() = InkChange(added = removed, removed = added)
    fun applyTo(strokes: List<Stroke>): List<Stroke> {
        val gone = removed.mapTo(HashSet()) { it.id }
        return (strokes.filterNot { it.id in gone } + added).sortedBy { it.position }
    }
}

class InkHistory {
    private val done = ArrayDeque<InkChange>()
    private val undone = ArrayDeque<InkChange>()
    val canUndo get() = done.isNotEmpty()
    val canRedo get() = undone.isNotEmpty()

    fun record(change: InkChange) {
        done.addLast(change)
        if (done.size > 200) done.removeFirst()
        undone.clear()
    }

    /** The change to apply in order to undo, or null. */
    fun undo(): InkChange? = done.removeLastOrNull()?.also(undone::addLast)?.inverse()
    fun redo(): InkChange? = undone.removeLastOrNull()?.also(done::addLast)
}
