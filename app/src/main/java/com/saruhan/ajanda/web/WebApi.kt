package com.saruhan.ajanda.web

import android.annotation.SuppressLint
import android.content.Context
import com.saruhan.ajanda.R
import com.saruhan.ajanda.core.Lang
import com.saruhan.ajanda.core.MapEditor
import com.saruhan.ajanda.core.MapFolder
import com.saruhan.ajanda.core.NodeSize
import com.saruhan.ajanda.core.Notebook
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.Paper
import com.saruhan.ajanda.core.Stroke
import com.saruhan.ajanda.core.Task
import com.saruhan.ajanda.core.decodePoints
import com.saruhan.ajanda.data.Repository
import com.saruhan.ajanda.ui.BranchColors
import com.saruhan.ajanda.ui.Editors
import com.saruhan.ajanda.ui.MapSession
import com.saruhan.ajanda.ui.PageState
import com.saruhan.ajanda.ui.iconOf
import com.saruhan.ajanda.ui.label
import com.saruhan.ajanda.ui.suggestedIcon
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.FileNotFoundException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.FlowPreview
import kotlinx.coroutines.awaitCancellation
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.conflate
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.merge
import kotlinx.coroutines.flow.onEach
import kotlinx.coroutines.withContext
import kotlinx.serialization.Serializable
import kotlinx.serialization.SerializationException
import kotlinx.serialization.json.Json

private val json = Json { encodeDefaults = true; ignoreUnknownKeys = true }

@Serializable private data class Login(val code: String)
@Serializable private data class Id(val id: String)
@Serializable private data class Title(val title: String, val id: String? = null)
/** Something new called [title] in the folder [to], or things being moved there; the top without it. */
@Serializable private data class Placed(val title: String = "", val to: String? = null, val ids: List<String> = emptyList())

@Serializable private data class ThumbNode(val x: Float, val y: Float, val color: Int, val parent: Int)
@Serializable private data class MapItem(val id: String, val title: String, val folder: String?, val nodes: List<ThumbNode>)
@Serializable private data class Link(val target: String, val mapId: String, val nodeId: String)
@Serializable private data class MapList(val maps: List<MapItem>, val links: List<Link>, val folders: List<MapFolder>)

@Serializable private data class NodeView(
    val id: String, val parentId: String?, val x: Float, val y: Float, val w: Float, val h: Float, val text: String, val lines: List<String>,
    val color: Int, val collapsed: Boolean, val kids: Int, val picture: Boolean, val icon: String?, val ownIcon: String?, val number: Int,
    val task: String?, val page: String?,
)
@Serializable private data class MapView(
    val id: String, val title: String, val revision: Int, val canUndo: Boolean, val canRedo: Boolean, val nodes: List<NodeView>,
    /** What the edit made, so the browser can go there. */
    val made: String? = null,
)
@Serializable private data class MapOp(
    val id: String, val op: String, val node: String = "", val text: String = "", val dx: Float = 0f, val dy: Float = 0f,
    val color: Int = 0, val icon: String? = null,
)

@Serializable private data class PageItem(val id: String, val notebookId: String, val label: String)
@Serializable private data class Notes(val notebooks: List<BookItem>, val pages: List<PageItem>)
@Serializable private data class BookItem(val id: String, val title: String, val color: Int, val icon: String?)
@Serializable private data class PageView(
    val id: String, val revision: Int, val canUndo: Boolean, val canRedo: Boolean, val title: String, val text: String, val paper: Paper,
    /** Null when the browser already knows the ink. */
    val strokes: List<Stroke>? = null, val drawn: Stroke? = null,
)
@Serializable private data class PageOp(
    val id: String, val op: String, val text: String = "", val paper: Paper = Paper.LINED, val points: String = "", val color: Int = 0,
    val width: Float = 2.6f, val highlighter: Boolean = false, val strokes: Set<String> = emptySet(),
)

@Serializable private data class Speech(val code: String, val rtl: Boolean, val texts: Map<String, String>)

private const val COOKIE = "ajanda"
private const val MAX_TEXT = 400_000 // A row must fit in SQLite's 2 MB window.
private val Assets = mapOf(
    "/" to ("index.html" to "text/html; charset=utf-8"), "/app.css" to ("app.css" to "text/css; charset=utf-8"),
    "/app.js" to ("app.js" to "text/javascript; charset=utf-8"), "/map.js" to ("map.js" to "text/javascript; charset=utf-8"),
    "/page.js" to ("page.js" to "text/javascript; charset=utf-8"), "/lists.js" to ("lists.js" to "text/javascript; charset=utf-8"), "/ui.js" to ("ui.js" to "text/javascript; charset=utf-8"),
)

/** Pages have no end, but a stroke must still be on one. */
private const val FAR = 1_000_000f

/** What the browser can ask for. Edits to maps and pages go through the same editors as on the screen. */
class WebApi(private val context: Context, private val repo: Repository, private val editors: Editors, private val link: WebLink) {

    suspend fun handle(request: Request): Reply {
        if (request.method == "GET") public(request.path)?.let { return it }
        if (request.path == "/api/login" && request.method == "POST") {
            val pass = link.enter(request.json<Login>(200).code.filter(Char::isDigit)) ?: throw HttpError(403)
            return ok("{}", "Set-Cookie" to "$COOKIE=$pass; Path=/; Max-Age=7776000; HttpOnly; SameSite=Strict")
        }
        val pass = request.cookie(COOKIE)
        if (!link.knows(pass)) throw HttpError(401)
        return try {
            when (request.method) {
                "GET" -> get(request.path)
                "POST" -> {
                    if (request.path == "/api/logout") link.leave(pass!!)
                    post(request)
                }
                else -> throw HttpError(405)
            }
        } catch (e: IllegalArgumentException) { // Includes SerializationException.
            throw HttpError(400)
        }
    }

    @SuppressLint("ResourceType") // A font is a file like any raw one.
    private fun public(path: String): Reply? {
        Assets[path]?.let { (file, type) ->
            return Reply(200, type, context.assets.open("web/$file").use { it.readBytes() })
        }
        val day = mapOf("Cache-Control" to "max-age=86400")
        return when (path) {
            "/icons.json" -> Reply(200, "application/json", webIcons().toByteArray())
            "/lang.json" -> Lang.current.let { ok(Speech(it.lang.code, it.lang.rtl, it.texts)) }
            "/title.ttf" -> Reply(200, "font/ttf", context.resources.openRawResource(R.font.bricolage).use { it.readBytes() }, day)
            // The device's own font, so that text breaks into the same lines as beside the ink on the tablet.
            "/body.ttf" -> try {
                Reply(200, "font/ttf", File("/system/fonts/Roboto-Regular.ttf").readBytes(), day)
            } catch (_: FileNotFoundException) { Reply(404) }
            else -> null
        }
    }

    private suspend fun get(path: String): Reply = when {
        path == "/api/tasks" -> ok(repo.tasks.first())
        path == "/api/maps" -> ok(maps())
        path == "/api/notes" -> ok(notes())
        path == "/api/events" -> events()
        path == "/api/backup" -> ByteArrayOutputStream().let {
            repo.exportTo(it)
            Reply(200, "application/json", it.toByteArray(), mapOf("Content-Disposition" to "attachment; filename=\"ajanda-yedek.json\""))
        }
        path.startsWith("/api/map/") -> withContext(Dispatchers.Main) { ok(view(map(path.removePrefix("/api/map/")))) }
        path.startsWith("/api/page/") -> withContext(Dispatchers.Main) { ok(view(page(path.removePrefix("/api/page/")), ink = true)) }
        else -> throw HttpError(404)
    }

    private suspend fun post(request: Request): Reply {
        when (request.path) {
            "/api/logout" -> return ok("{}", "Set-Cookie" to "$COOKIE=; Path=/; Max-Age=0")
            "/api/task" -> {
                val task = request.json<Task>().let { it.copy(title = it.title.trim()) }
                require(task.title.isNotEmpty() && task.title.length + task.notes.length <= MAX_TEXT)
                require(task.day == null || task.day in -36_500..63_000)
                require(task.reminderMinute == null || task.day != null && task.reminderMinute in 0 until 1440)
                repo.save(task)
                return ok(task)
            }
            "/api/task/delete" -> repo.deleteTask(request.json<Id>().id)
            "/api/map/new" -> return request.json<Placed>().let { ok(Id(repo.createMap(name(it.title), it.to).id)) }
            "/api/map/move" -> request.json<Placed>().let { repo.moveMaps(it.ids, it.to) }
            "/api/folder/new" -> {
                val body = request.json<Placed>()
                val folder = MapFolder(title = name(body.title), parentId = body.to, color = repo.folders.first().size % BranchColors.size)
                repo.save(folder)
                return ok(Id(folder.id))
            }
            "/api/folder/rename" -> request.json<Title>().let { repo.renameFolder(it.id ?: throw HttpError(400), name(it.title)) }
            "/api/folder/move" -> request.json<Placed>().let { repo.moveFolder(it.ids.singleOrNull() ?: throw HttpError(400), it.to) }
            "/api/folder/delete" -> repo.deleteFolder(request.json<Id>().id)
            "/api/map/import" -> {
                // Any type but this could be sent by a form on another site.
                if (request.header("content-type") != "application/octet-stream") throw HttpError(415)
                try { repo.addMaps(request.body(8_000_000).inputStream(), request.header("x-folder")) } catch (e: HttpError) { throw e } catch (_: Exception) { throw HttpError(400) }
            }
            "/api/map/delete" -> request.json<Id>().id.let { repo.deleteMap(it); withContext(Dispatchers.Main) { editors.maps.drop(it) } }
            "/api/map/edit" -> return edit(request.json<MapOp>())
            "/api/notebook/new" -> {
                val book = Notebook(title = request.name(), color = repo.notebooks.first().size % BranchColors.size)
                repo.save(book)
                return ok(newPage(book.id))
            }
            "/api/notebook/rename" -> {
                val body = request.json<Title>()
                val book = repo.notebooks.first().find { it.id == body.id } ?: throw HttpError(404)
                require(body.title.isNotBlank() && body.title.length < 1000)
                repo.save(book.copy(title = body.title.trim()))
            }
            "/api/notebook/delete" -> repo.deleteNotebook(request.json<Id>().id)
            "/api/page/new" -> {
                val book = request.json<Id>().id
                if (repo.notebooks.first().none { it.id == book }) throw HttpError(404)
                return ok(newPage(book))
            }
            "/api/page/delete" -> request.json<Id>().id.let { repo.deletePage(it); withContext(Dispatchers.Main) { editors.pages.drop(it) } }
            "/api/page/edit" -> return edit(request.json<PageOp>())
            else -> throw HttpError(404)
        }
        return ok("{}")
    }

    private suspend fun newPage(book: String): PageItem {
        val page = Page(notebookId = book, paper = repo.pages.first().lastOrNull { it.notebookId == book }?.paper ?: Paper.LINED)
        repo.save(page)
        return PageItem(page.id, book, "")
    }

    private suspend fun maps(): MapList {
        val nodes = repo.nodes.first()
        val byMap = nodes.groupBy { it.mapId }
        return MapList(
            repo.maps.first().mapNotNull { map ->
                val mine = byMap[map.id].orEmpty()
                if (mine.none { it.parentId == null }) return@mapNotNull null
                val placed = MapEditor(mine) { NodeSize(100f, 34f) }.placed()
                val at = placed.withIndex().associate { (i, p) -> p.node.id to i }
                MapItem(map.id, map.title, map.folderId, placed.map { ThumbNode(it.x, it.y, it.node.color, at[it.node.parentId] ?: -1) })
            },
            nodes.flatMap { node -> listOfNotNull(node.taskId, node.pageId).map { Link(it, node.mapId, node.id) } },
            repo.folders.first(),
        )
    }

    private suspend fun notes() = Notes(
        repo.notebooks.first().map { BookItem(it.id, it.title, it.color, suggestedIcon(it.title)) },
        repo.pages.first().groupBy { it.notebookId!! }.flatMap { (book, pages) ->
            pages.mapIndexed { i, page -> PageItem(page.id, book, page.label(i).take(200)) }
        },
    )

    private suspend fun map(id: String): MapSession {
        // An editor may still be open for a map deleted on the tablet.
        repo.map(id) ?: throw HttpError(404)
        return editors.maps.open(id) ?: throw HttpError(404)
    }

    private suspend fun page(id: String): PageState {
        if (!id.startsWith("journal-")) repo.page(id) ?: throw HttpError(404)
        return editors.pages.open(id) ?: throw HttpError(404)
    }

    private suspend fun view(map: MapSession, made: String? = null): MapView {
        val tasks = repo.tasks.first().mapTo(HashSet()) { it.id }
        val pages = repo.pages.first().mapTo(HashSet()) { it.id }
        val root = map.editor.root
        return MapView(map.id, root.text, map.revision, map.editor.canUndo, map.editor.canRedo, map.placed.map { p ->
            val node = p.node
            val layout = map.text.layout(node)
            val shown = layout.layoutInput.text.text
            NodeView(
                node.id, node.parentId, p.x, p.y, p.size.width, p.size.height, node.text,
                List(layout.lineCount) { shown.substring(layout.getLineStart(it), layout.getLineEnd(it)).trim() },
                node.color.mod(BranchColors.size), node.collapsed, p.childCount, map.text.hasPicture(node),
                if (node.icon == "") null else iconOf(node, node.parentId == null || node.parentId == root.id), node.icon, node.position + 1,
                // Links to what was just made may not have reached the lists yet.
                node.taskId?.takeIf { it in tasks || it == made }, node.pageId?.takeIf { it in pages || it == made },
            )
        }, made)
    }

    private suspend fun edit(op: MapOp): Reply = withContext(Dispatchers.Main) {
        val map = map(op.id)
        val editor = map.editor
        val node = editor.node(op.node)
        if (node == null && op.op !in listOf("undo", "redo", "tidy")) throw HttpError(409)
        val text = op.text.trim()
        require(text.length <= 5000 && op.dx.isFinite() && op.dy.isFinite())
        var made: String? = null
        when (op.op) {
            "child", "sibling" -> {
                require(text.isNotEmpty())
                map.change { made = if (op.op == "child") editor.addChild(op.node, text) else editor.addSibling(op.node, text) }
            }
            "rename" -> { require(text.isNotEmpty()); map.change { editor.setText(op.node, text) } }
            "move" -> { require(node!!.parentId != null); map.change { editor.moveBy(op.node, op.dx, op.dy) } }
            "color" -> map.change { editor.setColor(op.node, op.color.mod(BranchColors.size)) }
            "icon" -> map.change { editor.setIcon(op.node, op.icon) }
            "toggle" -> { require(node!!.parentId != null); map.change { editor.toggle(op.node) } }
            "reveal" -> map.reveal(op.node)
            "delete" -> map.change { editor.delete(op.node) }
            "undo" -> map.change(editor::undo)
            "redo" -> map.change(editor::redo)
            "tidy" -> map.change(editor::tidy)
            "task" -> made = node!!.taskId?.takeIf { id -> repo.tasks.first().any { it.id == id } } ?: map.makeTask(op.node).id
            "page" -> made = node!!.pageId?.takeIf { repo.page(it) != null } ?: map.makePage(op.node)?.id
            else -> throw HttpError(400)
        }
        ok(view(map, made))
    }

    private fun view(state: PageState, ink: Boolean = false, drawn: Stroke? = null) = PageView(
        state.page.id, state.revision, state.canUndo, state.canRedo, state.page.title, state.page.text, state.page.paper,
        state.strokes.takeIf { ink }, drawn,
    )

    private suspend fun edit(op: PageOp): Reply = withContext(Dispatchers.Main) {
        val state = page(op.id)
        require(op.text.length <= MAX_TEXT)
        when (op.op) {
            "text" -> state.update { it.copy(text = op.text) }
            "title" -> state.update { it.copy(title = op.text.take(1000)) }
            "paper" -> state.update { it.copy(paper = op.paper) }
            "draw" -> {
                val points = decodePoints(op.points)
                require(points.size in 1..20_000 && points.all { it.x in -50f..FAR && it.y in -50f..FAR && it.pressure in 0f..1f })
                return@withContext ok(view(state, drawn = state.draw(op.points, op.color.mod(5), op.width.coerceIn(1f, 8f), op.highlighter)))
            }
            "erase" -> state.remove(op.strokes)
            "undo" -> state.undo()
            "redo" -> state.redo()
            else -> throw HttpError(400)
        }
        ok(view(state, ink = op.op == "undo" || op.op == "redo"))
    }

    /** Tells the browser what to load again: everything once at the start, then whatever changes. */
    private fun events() = Reply(200, "text/event-stream", stream = { out ->
        link.count(1)
        try {
            val lists = listOf(
                repo.tasks.map { "tasks" }, combine(repo.maps, repo.nodes, repo.folders) { _, _, _ -> "maps" }, combine(repo.notebooks, repo.pages) { _, _ -> "notes" },
            ).map { it.calm() }
            val open = editors.changes.map {
                when (it) {
                    is MapSession -> "map ${it.id} ${it.revision}"
                    is PageState -> "page ${it.page.id} ${it.revision}"
                    else -> ""
                }
            }
            // The regular beat is how a closed window is noticed.
            val beat = flow { while (true) { emit("beat"); delay(10_000) } }
            // The first one tells a page that missed a change.
            val language = Lang.changes.map { "language ${it.code}" }
            merge(open, beat, language, *lists.toTypedArray()).collect {
                withContext(Dispatchers.IO) { out.write("data: $it\n\n".toByteArray()); out.flush() }
            }
        } finally {
            link.count(-1)
        }
    })

    /** At most a few times a second, however fast someone types. */
    private fun Flow<String>.calm() = conflate().onEach { delay(200) }

    private inline fun <reified T> Request.json(limit: Int = 4_000_000): T {
        // Asking for this type keeps other sites from sending anything, as the browser first asks us for permission.
        if (header("content-type")?.startsWith("application/json") != true) throw HttpError(415)
        val text = body(limit).decodeToString()
        return try { json.decodeFromString(text) } catch (_: SerializationException) { throw HttpError(400) }
    }

    private fun Request.name() = name(json<Title>().title)
    private fun name(text: String) = text.trim().also { require(it.isNotEmpty() && it.length < 1000) }

    private inline fun <reified T> ok(value: T) = ok(json.encodeToString(value))
    private fun ok(text: String, vararg headers: Pair<String, String>) = Reply(200, "application/json", text.toByteArray(), headers.toMap())
}
