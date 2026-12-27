package com.saruhan.ajanda.data

import com.saruhan.ajanda.core.InkChange
import com.saruhan.ajanda.core.MapFolder
import com.saruhan.ajanda.core.MapNode
import com.saruhan.ajanda.core.MindMap
import com.saruhan.ajanda.core.Notebook
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.Stroke
import com.saruhan.ajanda.core.Task
import java.io.InputStream
import java.io.OutputStream
import java.text.Collator
import java.util.Locale
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/**
 * All storage access. Writes are queued and run one at a time in call order, outliving the screen that
 * made them; reads that open an editor wait for earlier writes, so nothing just typed is missed.
 */
class Repository(
    private val dao: AjandaDao,
    scope: CoroutineScope,
    private val onTaskChanged: (id: String, task: Task?) -> Unit = { _, _ -> },
) {
    private val queue = Channel<suspend () -> Unit>(Channel.UNLIMITED)

    init {
        scope.launch { for (job in queue) job() }
    }

    private fun write(block: suspend () -> Unit) {
        queue.trySend(block)
    }

    private suspend fun <T> inOrder(block: suspend () -> T): T {
        val result = CompletableDeferred<Result<T>>()
        write { result.complete(runCatching { block() }) }
        return result.await().getOrThrow()
    }

    /** Most important first, then by reminder time, then oldest first. */
    val tasks = dao.tasks().map { list ->
        list.sortedWith(compareByDescending<Task> { it.priority }.thenBy(nullsLast()) { it.reminderMinute })
    }
    val maps = dao.maps()
    /** In alphabetical order. */
    val folders = dao.folders().map { list -> list.sortedWith(compareBy(Collator.getInstance(Locale.forLanguageTag("tr"))) { it.title }) }
    val nodes = dao.nodes()
    val notebooks = dao.notebooks()
    val pages = dao.pages()

    fun save(task: Task) = write {
        dao.putTask(task)
        onTaskChanged(task.id, task)
    }

    fun deleteTask(id: String) = write {
        dao.deleteTask(id)
        onTaskChanged(id, null)
    }

    fun createMap(title: String, folderId: String? = null): MindMap {
        val map = MindMap(title = title, folderId = folderId)
        saveMap(map, listOf(MapNode(mapId = map.id, parentId = null, text = title)))
        return map
    }

    /** Adds the maps in a file next to the existing ones, or throws and changes nothing. Returns how many. */
    suspend fun addMaps(input: InputStream, folderId: String? = null): Int {
        val maps = withContext(Dispatchers.IO) { readMaps(input) }
        val now = System.currentTimeMillis()
        // The newest map is listed first, so the file's order is kept by ageing each one a little.
        inOrder { dao.addMaps(maps.mapIndexed { i, (map, nodes) -> map.copy(updatedAt = now - i, folderId = folderId) to nodes }) }
        return maps.size
    }

    suspend fun map(id: String): MindMap? = inOrder { dao.map(id) }
    fun saveMap(map: MindMap, nodes: List<MapNode>) = write { dao.saveMap(map, nodes) }
    fun deleteMap(id: String) = write { dao.deleteMap(id) }
    suspend fun nodesOf(mapId: String): List<MapNode> = inOrder { dao.nodesOf(mapId) }

    fun save(folder: MapFolder) = write { dao.addFolder(folder) }
    fun renameFolder(id: String, title: String) = write { dao.renameFolder(id, title) }
    fun moveFolder(id: String, to: String?) = write { dao.moveFolder(id, to) }
    fun moveMaps(ids: List<String>, to: String?) = write { dao.moveMaps(ids, to) }
    /** Keeps the maps and folders inside, one level up. */
    fun deleteFolder(id: String) = write { dao.deleteFolder(id) }

    fun save(notebook: Notebook) = write { dao.putNotebook(notebook) }
    fun deleteNotebook(id: String) = write { dao.deleteNotebook(id) }

    fun save(page: Page) = write { dao.putPage(page) }
    fun deletePage(id: String) = write { dao.deletePage(id) }
    suspend fun page(id: String): Page? = inOrder { dao.page(id) }
    suspend fun strokesOf(pageId: String): List<Stroke> = inOrder { dao.strokesOf(pageId) }
    fun changeInk(page: Page, change: InkChange) = write { dao.changeInk(page, change.added, change.removed) }

    suspend fun exportTo(out: OutputStream) = inOrder { writeBackup(dao.snapshot(), out) }

    /** Replaces everything with the backup, or throws and changes nothing. */
    suspend fun importFrom(input: InputStream) = inOrder {
        val backup = readBackup(input)
        val old = dao.allTasks()
        dao.replaceAll(backup)
        old.forEach { onTaskChanged(it.id, null) }
        backup.tasks.forEach { onTaskChanged(it.id, it) }
    }
}
