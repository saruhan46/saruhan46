package com.saruhan.ajanda.data

import android.util.Xml
import com.saruhan.ajanda.core.BRANCH_COLORS
import com.saruhan.ajanda.core.MapNode
import com.saruhan.ajanda.core.MindMap
import com.saruhan.ajanda.core.UNPLACED
import com.saruhan.ajanda.core.t
import org.xmlpull.v1.XmlPullParser
import java.io.BufferedInputStream
import java.io.FilterInputStream
import java.io.InputStream
import java.util.zip.ZipInputStream

/** Reads one FreeMind, Freeplane or Docear map (.mm), or every such map in a zip. Throws if there is none. */
fun readMaps(input: InputStream): List<Pair<MindMap, List<MapNode>>> {
    val stream = BufferedInputStream(input)
    stream.mark(2)
    val zipped = stream.read() == 'P'.code && stream.read() == 'K'.code
    stream.reset()
    if (!zipped) return listOf(readMap(stream))
    val zip = ZipInputStream(stream)
    val maps = generateSequence { zip.nextEntry }
        .filter { !it.isDirectory && it.name.endsWith(".mm", ignoreCase = true) }
        .map { entry ->
            // The parser must not close the archive it reads from.
            entry.name to readMap(object : FilterInputStream(zip) { override fun close() = Unit })
        }.toList()
    require(maps.isNotEmpty()) { "No map in archive" }
    return maps.sortedBy { it.first }.map { it.second }
}

/** FreeMind's own icons that have a counterpart here. */
private val Icons = mapOf(
    "idea" to "idea", "help" to "question", "yes" to "warning", "messagebox_warning" to "warning", "stop" to "block", "closed" to "block",
    "button_cancel" to "block", "button_ok" to "check", "bookmark" to "star", "flag" to "flag", "calendar" to "time", "clock" to "time",
    "hourglass" to "time", "attach" to "document", "edit" to "document", "group" to "group", "male1" to "person", "female1" to "person",
    "gohome" to "home", "launch" to "rocket", "internet" to "world", "Mail" to "send",
)

private class Draft(val node: MapNode, val left: Boolean?) {
    var children = 0
    var text: String? = null
    var icon: String? = null
}

private fun readMap(input: InputStream): Pair<MindMap, List<MapNode>> {
    val xml = Xml.newPullParser()
    xml.setInput(input, null)
    val map = MindMap(title = "")
    val open = ArrayDeque<Draft>()
    val done = ArrayList<Draft>()
    var rich: StringBuilder? = null
    while (xml.next() != XmlPullParser.END_DOCUMENT) when (xml.eventType) {
        XmlPullParser.START_TAG -> when (xml.name) {
            "node" -> {
                val parent = open.lastOrNull()
                require(parent != null || done.isEmpty()) { "More than one root" }
                val position = parent?.let { it.children++ } ?: 0
                val draft = Draft(
                    MapNode(
                        mapId = map.id, parentId = parent?.node?.id, position = position,
                        text = xml.getAttributeValue(null, "TEXT").orEmpty(),
                        color = if (open.size == 1) position % BRANCH_COLORS else parent?.node?.color ?: 0,
                        collapsed = parent != null && xml.getAttributeValue(null, "FOLDED") == "true",
                    ),
                    when (xml.getAttributeValue(null, "POSITION")) { "left", "top_or_left" -> true; null -> null; else -> false },
                )
                open += draft
                done += draft
            }
            "icon" -> open.lastOrNull()?.let { it.icon = it.icon ?: Icons[xml.getAttributeValue(null, "BUILTIN")] }
            // Formatted text replaces the TEXT attribute; notes and details are not branches.
            "richcontent" -> if (xml.getAttributeValue(null, "TYPE") == "NODE") rich = StringBuilder()
        }
        XmlPullParser.TEXT -> rich?.append(xml.text)
        XmlPullParser.END_TAG -> when (xml.name) {
            "node" -> open.removeLast()
            "richcontent" -> { rich?.let { open.lastOrNull()?.text = it.toString() }; rich = null }
        }
    }
    val root = requireNotNull(done.firstOrNull()) { "No root" }
    val nodes = done.map { draft ->
        val node = draft.node.copy(icon = draft.icon, text = (draft.text ?: draft.node.text).replace(Regex("\\s+"), " ").trim())
        when (node.parentId) {
            null -> node
            // Without a stated side, the first half of the branches goes right and the rest left.
            root.node.id -> node.copy(x = if (draft.left ?: (node.position >= (root.children + 1) / 2)) -UNPLACED else UNPLACED)
            else -> node.copy(x = UNPLACED)
        }
    }
    val title = nodes.first().text.ifEmpty { t("Adsız harita") }
    return map.copy(title = title) to nodes.map { if (it.parentId == null) it.copy(text = title) else it }
}
