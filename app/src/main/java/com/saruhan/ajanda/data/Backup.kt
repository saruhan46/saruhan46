package com.saruhan.ajanda.data

import com.saruhan.ajanda.core.MapFolder
import com.saruhan.ajanda.core.MapNode
import com.saruhan.ajanda.core.MindMap
import com.saruhan.ajanda.core.Notebook
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.Stroke
import com.saruhan.ajanda.core.Task
import com.saruhan.ajanda.core.decodePoints
import com.saruhan.ajanda.core.tree
import java.io.InputStream
import java.io.OutputStream
import kotlinx.serialization.ExperimentalSerializationApi
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.decodeFromStream
import kotlinx.serialization.json.encodeToStream

@Serializable
data class Backup(
    val version: Int,
    val tasks: List<Task>,
    val maps: List<MindMap>,
    val nodes: List<MapNode>,
    val notebooks: List<Notebook>,
    val pages: List<Page>,
    val strokes: List<Stroke>,
    /** Missing from backups made before maps had folders. */
    val folders: List<MapFolder> = emptyList(),
)

private val json = Json { ignoreUnknownKeys = true }

@OptIn(ExperimentalSerializationApi::class)
fun writeBackup(backup: Backup, out: OutputStream) = json.encodeToStream(backup, out)

/** Reads and fully checks a backup; throws before anything is stored if it cannot be used. */
@OptIn(ExperimentalSerializationApi::class)
fun readBackup(input: InputStream): Backup {
    val backup: Backup = json.decodeFromStream(input)
    require(backup.version == 1) { "Unknown backup version ${backup.version}" }
    val nodes = backup.nodes.groupBy { it.mapId }
    backup.maps.forEach { map ->
        require(nodes[map.id].orEmpty().count { it.parentId == null } == 1) { "Map ${map.id} has no single root" }
    }
    val folders = backup.folders.tree().mapTo(HashSet()) { (folder, _) -> folder.id }
    require(folders.size == backup.folders.size && backup.maps.all { it.folderId == null || it.folderId in folders }) { "Folders do not add up" }
    backup.strokes.forEach { require(decodePoints(it.points).isNotEmpty()) { "Empty stroke ${it.id}" } }
    return backup
}
