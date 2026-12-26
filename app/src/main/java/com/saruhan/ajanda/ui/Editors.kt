package com.saruhan.ajanda.ui

import android.content.Context
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.text.TextMeasurer
import androidx.compose.ui.text.font.createFontFamilyResolver
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import com.saruhan.ajanda.core.MapEditor
import com.saruhan.ajanda.core.MapNode
import com.saruhan.ajanda.core.MindMap
import com.saruhan.ajanda.core.Notebook
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.Task
import com.saruhan.ajanda.core.UNPLACED
import com.saruhan.ajanda.data.Repository
import kotlinx.coroutines.channels.BufferOverflow
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.first
import java.lang.ref.WeakReference

val LocalEditors = staticCompositionLocalOf<Editors> { error("No editors") }

/**
 * The maps and pages open for editing. The screens and the web link share them, so both work on the same
 * copy and neither overwrites the other. Main thread only.
 */
class Editors(private val repo: Repository, context: Context) {
    private val fonts = createFontFamilyResolver(context.applicationContext)

    /** An editor whose contents changed, here or on the web. */
    val changes = MutableSharedFlow<Any>(extraBufferCapacity = 64, onBufferOverflow = BufferOverflow.DROP_OLDEST)

    val maps = Sessions { id ->
        val map = repo.map(id)
        val nodes = repo.nodesOf(id)
        val root = nodes.find { it.parentId == null }
        if (map == null || root == null) null else {
            val text = NodeText(TextMeasurer(fonts, Density(1f), LayoutDirection.Ltr, 0), root.id)
            MapSession(map, nodes, text, repo) { changes.tryEmit(it) }
        }
    }

    val pages = Sessions { id ->
        val page = repo.page(id) ?: id.removePrefix("journal-").takeIf { it != id }?.toLongOrNull()?.let(Page::journal)
        page?.let { PageState(it, repo.strokesOf(id), repo) { state -> changes.tryEmit(state) } }
    }

    /** Forgets everything open, after a backup replaced it. */
    fun clear() { maps.clear(); pages.clear() }
}

/** Open editors by id. The latest few stay in memory, and any other for as long as a screen shows it. */
class Sessions<T : Any>(private val load: suspend (String) -> T?) {
    private val all = HashMap<String, WeakReference<T>>()
    private val recent = ArrayDeque<T>()

    suspend fun open(id: String): T? {
        val found = all[id]?.get() ?: load(id)?.let { loaded ->
            // Another caller may have opened it meanwhile.
            all[id]?.get() ?: loaded.also { all[id] = WeakReference(it) }
        } ?: return null
        recent.remove(found)
        recent.addLast(found)
        if (recent.size > 6) recent.removeFirst()
        return found
    }

    fun drop(id: String) { all.remove(id)?.get()?.let(recent::remove) }
    fun clear() { all.clear(); recent.clear() }
}

@Stable
class MapSession internal constructor(
    private val map: MindMap, loaded: List<MapNode>, internal val text: NodeText, private val repo: Repository,
    private val onChange: (MapSession) -> Unit,
) {
    val id get() = map.id
    val editor = run {
        val before = MapEditor(loaded, text::plainSize)
        // A tidy map from before branches had pictures is laid out again to make room for them.
        MapEditor(
            if (before.isTidy) before.nodes.map { if (it.parentId == null) it else it.copy(x = if (it.x < 0) -UNPLACED else UNPLACED, y = 0f) }
            else loaded,
            text::size,
        )
    }
    var placed by mutableStateOf(editor.placed())
        private set
    var revision = 0
        private set

    /** Shows an edit without storing it yet. */
    fun refresh() {
        placed = editor.placed()
        revision++
        onChange(this)
    }

    fun change(edit: () -> Unit) {
        edit()
        refresh()
        repo.saveMap(map.copy(title = editor.root.text, updatedAt = System.currentTimeMillis()), editor.nodes)
    }

    /** Unfolds whatever hides the branch. */
    fun reveal(id: String) {
        var parent = editor.node(id)?.parentId
        while (parent != null) {
            val node = editor.node(parent) ?: break
            if (node.collapsed) change { editor.toggle(node.id) }
            parent = node.parentId
        }
    }

    fun makeTask(id: String): Task {
        val node = editor.node(id)!!
        val task = Task(title = node.text)
        repo.save(task)
        change { editor.setLink(id, task.id, node.pageId) }
        return task
    }

    /** Notes made from a map gather in a notebook named after it. */
    suspend fun makePage(id: String): Page? {
        val notebooks = repo.notebooks.first()
        val node = editor.node(id) ?: return null
        val book = notebooks.find { it.title == editor.root.text }
            ?: Notebook(title = editor.root.text, color = notebooks.size % BranchColors.size).also(repo::save)
        val page = Page(notebookId = book.id, title = node.text)
        repo.save(page)
        change { editor.setLink(id, node.taskId, page.id) }
        return page
    }
}
