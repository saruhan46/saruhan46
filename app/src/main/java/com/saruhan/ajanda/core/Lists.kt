package com.saruhan.ajanda.core

// Lists are part of the text itself, as "• ", "1. " or "1.1. " before a line, so they need no storage of their own.
// assets/web/lists.js does the same for the web; src/test/resources/lists.json holds the cases for both.

/** [NUMBER] counts 1. a. i. by level, [OUTLINE] 1. 1.1. 1.1.1. */
enum class ListKind { BULLET, NUMBER, OUTLINE }

/** A text and what is selected in it. */
data class Typed(val text: String, val start: Int, val end: Int = start)

private const val INDENT = 6
private const val DEEPEST = 8
private const val BULLETS = "•◦▪"
/** Follows an outline's number where the others have a plain space, as "1." alone could be either. */
private const val FIRM_SPACE = '\u00A0'
private val Head = Regex("^( *)(?:([$BULLETS])|(\\d{1,3})((?:\\.\\d{1,3})*)\\.|([a-z]{1,8})\\.)([ $FIRM_SPACE])")
private val Roman = Regex("[ivxlc]+")

/** [head] is what stands before the [body]: the indent and marker of an item. */
private data class Line(val head: String, val body: String, val kind: ListKind? = null, val level: Int = 0, val number: Int = 1) {
    /** What the list goes on from if this line stops being its first. */
    val start get() = number.takeIf { kind != null && level == 0 }
    fun plain() = Line("", body)
}

private fun read(line: String): Line {
    val plain = Line("", line)
    val match = Head.find(line) ?: return plain
    val (indent, bullet, number, more, letters, space) = match.destructured
    val level = indent.length / INDENT
    val firm = space[0] == FIRM_SPACE
    val kind = when {
        level > DEEPEST -> null
        bullet.isNotEmpty() -> ListKind.BULLET.takeIf { !firm }
        number.isNotEmpty() -> if (firm) ListKind.OUTLINE else ListKind.NUMBER.takeIf { more.isEmpty() && level % 3 == 0 }
        firm -> null
        level % 3 == 1 -> ListKind.NUMBER.takeIf { letters.length <= 2 }
        level % 3 == 2 -> ListKind.NUMBER.takeIf { Roman.matches(letters) }
        else -> null
    } ?: return plain
    return Line(match.value, line.substring(match.value.length), kind, level, number.toIntOrNull()?.takeIf { level == 0 } ?: 1)
}

private fun letters(n: Int): String = if (n > 26) letters((n - 1) / 26) + letters((n - 1) % 26 + 1) else ('a' + n - 1).toString()

private fun roman(n: Int): String {
    var left = n
    return buildString {
        for ((value, sign) in listOf(100 to "c", 90 to "xc", 50 to "l", 40 to "xl", 10 to "x", 9 to "ix", 5 to "v", 4 to "iv", 1 to "i"))
            while (left >= value) { append(sign); left -= value }
    }
}

private fun head(kind: ListKind, counts: List<Int>): String {
    val level = counts.lastIndex
    val n = counts.last()
    return " ".repeat(level * INDENT) + when (kind) {
        ListKind.BULLET -> "${BULLETS[level % BULLETS.length]} "
        ListKind.OUTLINE -> counts.joinToString(".") + "." + FIRM_SPACE
        ListKind.NUMBER -> when (level % 3) { 0 -> "$n"; 1 -> letters(n); else -> roman(n) } + ". "
    }
}

/** Counts again in every list that has a line from [from] to [to]. One that now begins there goes on from [start]. */
private fun count(lines: MutableList<Line>, from: Int, to: Int, start: Int?) {
    var i = from.coerceAtLeast(0)
    while (i in 1..lines.lastIndex && lines[i].kind != null && lines[i - 1].kind != null) i--
    while (i <= to.coerceAtMost(lines.lastIndex)) {
        if (lines[i].kind == null) { i++; continue }
        val first = i
        val counts = ArrayList<Int>()
        val kinds = ArrayList<ListKind?>()
        while (i < lines.size && lines[i].kind != null) {
            val line = lines[i]
            val level = line.level.coerceAtMost(if (i == first) 0 else counts.size)
            while (counts.size > level + 1) { counts.removeAt(counts.lastIndex); kinds.removeAt(kinds.lastIndex) }
            if (counts.size == level) { counts += 0; kinds += null }
            counts[level] = when {
                i == first -> (if (first >= from) start else null) ?: line.number
                kinds[level] == line.kind -> counts[level] + 1
                else -> 1
            }
            kinds[level] = line.kind
            lines[i] = line.copy(head = head(line.kind!!, counts), level = level, number = if (level == 0) counts[0] else 1)
            i++
        }
    }
}

/** A text by its lines, which keeps what is selected on the same words while the markers before them change. */
private class Draft(typed: Typed) {
    val lines = typed.text.split('\n').mapTo(ArrayList(), ::read)
    private val old = lines.toList()
    private val start = place(typed.text, typed.start)
    private val end = place(typed.text, typed.end)
    val from = minOf(start.first, end.first)
    /** A selection up to the very start of a line leaves that line out. */
    val to = maxOf(start.first, end.first).let { if (it > from && maxOf(start, end, compareBy({ p -> p.first }, { p -> p.second })).second == 0) it - 1 else it }

    private fun place(text: String, at: Int): Pair<Int, Int> {
        val line = text.substring(0, at).count { it == '\n' }
        return line to at - (text.lastIndexOf('\n', at - 1) + 1)
    }

    private fun at(place: Pair<Int, Int>): Int {
        val (line, column) = place
        val before = (0 until line).sumOf { lines[it].head.length + lines[it].body.length + 1 }
        val head = lines[line].head.length
        // Before or in the marker it stays there.
        return before + if (column < old[line].head.length) minOf(column, head) else head + (column - old[line].head.length).coerceAtMost(lines[line].body.length)
    }

    fun text() = lines.joinToString("\n") { it.head + it.body }
    fun typed() = Typed(text(), at(start), at(end))
    /** The result with the cursor before the words of a line. */
    fun typedAt(line: Int) = lines.take(line).sumOf { it.head.length + it.body.length + 1 }.let { Typed(text(), it + lines[line].head.length) }

    fun unlist(range: IntRange) {
        val start = lines[range.first].start
        for (i in range) lines[i] = lines[i].plain()
        count(lines, range.last + 1, range.last + 1, start)
    }
}

/** The kind of list the cursor is in. */
fun Typed.listKind(): ListKind? {
    val at = minOf(start, end)
    val begin = text.lastIndexOf('\n', at - 1) + 1
    return read(text.substring(begin, text.indexOf('\n', at).let { if (it < 0) text.length else it })).kind
}

/** Makes the selected lines a list, or plain again if they already are one. From inside a list all of it changes kind. */
fun Typed.toggleList(kind: ListKind): Typed = Draft(this).run {
    val now = lines[from].kind
    val chosen = if (from < to) (from..to).filter { lines[it].body.isNotBlank() || lines[it].kind != null } else listOf(from)
    if (chosen.isEmpty()) return this@toggleList
    if (chosen.all { lines[it].kind == kind }) unlist(from..to)
    else {
        var first = from
        var last = to
        if (from == to && now != null) {
            while (first > 0 && lines[first - 1].kind != null) first--
            while (last < lines.lastIndex && lines[last + 1].kind != null) last++
        }
        for (i in first..last) if (i in chosen || from == to && lines[i].kind == now) lines[i] = lines[i].copy(kind = kind)
        count(lines, first, last, null)
    }
    typed()
}

/** Moves the selected items [by] levels in or out. */
fun Typed.shiftList(by: Int): Typed = Draft(this).run {
    for (i in from..to) if (lines[i].kind != null) lines[i] = lines[i].copy(level = (lines[i].level + by).coerceIn(0, DEEPEST))
    count(lines, from, to, null)
    typed()
}

/** What typing makes of a list: a new line goes on with it, an empty item ends it, and a deleted one closes the gap. */
fun Typed.typedInList(before: Typed): Typed {
    if (text == before.text) return this
    // Only what stands after the cursor can be unchanged behind the edit.
    val room = minOf(before.text.length, text.length - end)
    var same = 0
    while (same < room && text[text.length - 1 - same] == before.text[before.text.length - 1 - same]) same++
    val most = minOf(before.text.length, text.length) - same
    var at = 0
    while (at < most && text[at] == before.text[at]) at++
    val added = text.substring(at, text.length - same)
    val gone = before.text.substring(at, before.text.length - same)

    val was = Draft(Typed(before.text, at))
    if (added.isEmpty() && gone.length == 1 && gone[0] != '\n') {
        // Backspace right behind a marker takes all of it.
        val head = was.lines[was.from].head.length
        if (head == 0 || at + 1 != before.text.lastIndexOf('\n', at - 1) + 1 + head) return this
        was.unlist(was.from..was.from)
        return was.typedAt(was.from)
    }
    if ('\n' !in added && '\n' !in gone) return this

    val now = Draft(this)
    val lines = now.lines
    val line = now.from
    if (added.endsWith('\n') && added.count { it == '\n' } == 1 && start == end && end == at + added.length && lines[line - 1].kind != null) {
        val above = lines[line - 1]
        val rest = lines[line].head + lines[line].body
        if (above.body.isBlank() && rest.isBlank()) {
            lines.removeAt(line)
            if (above.level > 0) {
                lines[line - 1] = above.copy(level = above.level - 1)
                count(lines, line - 1, line - 1, null)
            } else now.unlist(line - 1..line - 1)
            return now.typedAt(line - 1)
        }
        lines[line] = above.copy(body = rest)
        count(lines, line - 1, line, null)
        return now.typedAt(line)
    }
    val first = text.substring(0, at).count { it == '\n' }
    count(lines, first, first + added.count { it == '\n' }, was.lines[was.from].start)
    return now.typed()
}
