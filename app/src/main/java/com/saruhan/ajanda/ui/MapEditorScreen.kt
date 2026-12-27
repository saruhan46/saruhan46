package com.saruhan.ajanda.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.calculateCentroid
import androidx.compose.foundation.gestures.calculatePan
import androidx.compose.foundation.gestures.calculateZoom
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.absoluteOffset
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.wrapContentSize
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.automirrored.rounded.NoteAdd
import androidx.compose.material.icons.automirrored.rounded.Redo
import androidx.compose.material.icons.automirrored.rounded.Undo
import androidx.compose.material.icons.rounded.AccountTree
import androidx.compose.material.icons.rounded.AddTask
import androidx.compose.material.icons.rounded.AutoAwesome
import androidx.compose.material.icons.rounded.CenterFocusStrong
import androidx.compose.material.icons.rounded.Delete
import androidx.compose.material.icons.rounded.Edit
import androidx.compose.material.icons.rounded.SubdirectoryArrowRight
import androidx.compose.material.icons.rounded.UnfoldLess
import androidx.compose.material.icons.rounded.UnfoldMore
import androidx.compose.material.icons.rounded.VerticalAlignBottom
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.VerticalDivider
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.AbsoluteAlignment
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.positionChanged
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextLayoutResult
import androidx.compose.ui.text.TextMeasurer
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.saruhan.ajanda.core.MapNode
import com.saruhan.ajanda.core.MindMap
import com.saruhan.ajanda.core.NodeSize
import com.saruhan.ajanda.core.PlacedNode
import com.saruhan.ajanda.core.t
import com.saruhan.ajanda.data.Repository
import kotlinx.coroutines.launch

internal const val PAD_X = 18f
private const val PAD_Y = 11f
private const val BADGE = 24f
internal const val HANDLE = 11f
internal const val PICTURE = 32f

fun link(from: Offset, to: Offset) = Path().apply {
    moveTo(from.x, from.y)
    val bend = (to.x - from.x) * .5f
    cubicTo(from.x + bend, from.y, to.x - bend, to.y, to.x, to.y)
}

fun stroke(width: Float) = Stroke(width, cap = StrokeCap.Round)

/** Measures node text in map units (1 unit = 1 dp at zoom 1) and remembers the result. */
internal class NodeText(private val measurer: TextMeasurer, private val rootId: String) {
    private val cache = HashMap<Pair<Boolean, String>, TextLayoutResult>()

    fun layout(node: MapNode): TextLayoutResult {
        val root = node.parentId == null
        return cache.getOrPut(root to node.text) {
            measurer.measure(
                node.text.ifEmpty { "…" }, if (root) RootStyle else NodeStyle,
                constraints = Constraints(maxWidth = if (root) 320 else 250),
            )
        }
    }

    /** Main branches always carry a picture or their number, unless the user wants neither. */
    fun hasPicture(node: MapNode) = when (node.parentId) {
        null -> false
        rootId -> node.icon != ""
        else -> iconOf(node, false) != null
    }

    fun size(node: MapNode) = plainSize(node).let { if (hasPicture(node)) it.copy(width = it.width + PICTURE) else it }

    /** The size without a picture, by which maps were laid out before there were any. */
    fun plainSize(node: MapNode): NodeSize {
        val text = layout(node).size
        val badges = listOf(node.taskId, node.pageId).count { it != null }
        val extra = if (node.parentId == null) 8f else 0f
        return NodeSize(maxOf(text.width.toFloat(), 24f) + badges * BADGE + (PAD_X + extra) * 2, text.height + (PAD_Y + extra) * 2)
    }

    companion object {
        val NodeStyle = TextStyle(fontSize = 16.sp, lineHeight = 21.sp)
        val RootStyle = TextStyle(fontSize = 22.sp, lineHeight = 27.sp, fontFamily = Display, fontWeight = FontWeight.Bold)
    }
}

/** Map position and zoom on screen: screen = world * zoom + pan. */
@Stable
internal class Viewport {
    var zoom by mutableFloatStateOf(1f)
    var pan by mutableStateOf(Offset.Zero)
    var size = IntSize.Zero

    fun toWorld(screen: Offset) = (screen - pan) / zoom
    fun toScreen(x: Float, y: Float) = Offset(x, y) * zoom + pan

    fun zoomBy(factor: Float, around: Offset, unit: Float) {
        val next = (zoom * factor).coerceIn(.2f * unit, 3f * unit)
        pan = around - (around - pan) * (next / zoom)
        zoom = next
    }

    fun fit(placed: List<PlacedNode>, size: IntSize, unit: Float) {
        val left = placed.minOf { it.left }
        val right = placed.maxOf { it.right }
        val top = placed.minOf { it.top }
        val bottom = placed.maxOf { it.bottom }
        zoom = minOf(size.width / (right - left + 120), size.height / (bottom - top + 200), 1.15f * unit).coerceAtLeast(.2f * unit)
        pan = Offset(size.width / 2f, size.height / 2f) - Offset((left + right) / 2, (top + bottom) / 2) * zoom
    }

    /** Slides just enough to show [branches], without pushing [node] itself off the other edge. */
    fun reveal(branches: List<PlacedNode>, node: PlacedNode, unit: Float) {
        fun shift(low: Float, high: Float, nodeLow: Float, nodeHigh: Float, from: Float, to: Float) = when {
            high > to -> maxOf(to - high, minOf(from - nodeLow, 0f))
            low < from -> minOf(from - low, maxOf(to - nodeHigh, 0f))
            else -> 0f
        }
        val all = branches + node
        val edge = 40 * unit
        pan += Offset(
            shift(
                toScreen(all.minOf { it.left }, 0f).x, toScreen(all.maxOf { it.right }, 0f).x,
                toScreen(node.left, 0f).x, toScreen(node.right, 0f).x, edge, size.width - edge,
            ),
            shift(
                toScreen(0f, all.minOf { it.top }).y, toScreen(0f, all.maxOf { it.bottom }).y,
                toScreen(0f, node.top).y, toScreen(0f, node.bottom).y, edge, size.height - 90 * unit,
            ),
        )
    }

    fun centre(node: PlacedNode, size: IntSize, atHeight: Float = .5f) {
        pan = Offset(size.width / 2f, size.height * atHeight) - Offset(node.x, node.y) * zoom
    }
}

internal fun handleAt(p: PlacedNode, root: Boolean): Offset? =
    if (root || p.childCount == 0) null else Offset(if (p.node.x < 0) p.left - HANDLE - 3 else p.right + HANDLE + 3, p.y)

@Composable
fun MapEditorScreen(map: MindMap, repo: Repository, nav: Nav) {
    val editors = LocalEditors.current
    val session = produceState<MapSession?>(null) { value = editors.maps.open(map.id) }.value ?: return
    val editor = session.editor
    val text = session.text
    val placed by session::placed
    var selected by remember { mutableStateOf<String?>(null) }
    var naming by remember { mutableStateOf<Naming?>(null) }
    var picturing by remember { mutableStateOf<String?>(null) }
    val view = remember { Viewport() }
    val glide = remember { Glide() }
    val scope = rememberCoroutineScope()
    val tasks by repo.tasks.collectAsStateWithLifecycle(emptyList())
    val pages by repo.pages.collectAsStateWithLifecycle(emptyList())
    val unit = LocalDensity.current.density

    fun change(edit: () -> Unit) = session.change(edit)
    /** Folds or unfolds a branch in place while the rest of the map makes room, then shows what it opened. */
    fun toggle(id: String) {
        val old = placed
        val before = old.find { it.node.id == id } ?: return
        change { editor.toggle(id) }
        val after = placed.find { it.node.id == id } ?: return
        val moved = Offset(after.x - before.x, after.y - before.y)
        view.pan -= moved * view.zoom
        val still = view.pan
        if (!after.node.collapsed) view.reveal(placed.filter { it.node.parentId == id }, after, unit)
        glide.set(old.associate { it.node.id to Offset(it.x, it.y) + moved } + placed.filter { p -> old.none { it.node.id == p.node.id } }
            .associate { it.node.id to Offset(after.x, after.y) }, view.pan - still)
        scope.launch { glide.run() }
    }
    fun finishNaming() {
        val done = naming ?: return
        naming = null
        val name = done.value.text.trim()
        when {
            name.isNotEmpty() -> change { editor.setText(done.id, name, amend = done.isNew) }
            done.isNew -> { editor.abandon(done.id); session.refresh() }
        }
    }
    fun name(id: String, isNew: Boolean) {
        val now = editor.node(id)?.text.orEmpty()
        selected = id
        naming = Naming(id, isNew, TextFieldValue(now, TextRange(0, now.length)))
    }
    fun add(create: () -> String) {
        finishNaming()
        val id = create()
        session.refresh()
        name(id, true)
    }
    val back = { finishNaming(); nav.mapId = null; nav.folderId = map.folderId }
    BackHandler { if (naming != null) finishNaming() else if (selected != null) selected = null else back() }

    LaunchedEffect(placed) { if (placed.none { it.node.id == selected }) selected = null }

    Column(Modifier.fillMaxSize()) {
        Row(Modifier.padding(4.dp), verticalAlignment = Alignment.CenterVertically) {
            ToolButton(Icons.AutoMirrored.Rounded.ArrowBack, t("Haritalara dön")) { back() }
            Text(
                map.title, Modifier.weight(1f).padding(horizontal = 8.dp), style = MaterialTheme.typography.titleLarge,
                maxLines = 1, overflow = TextOverflow.Ellipsis,
            )
            ToolButton(Icons.AutoMirrored.Rounded.Undo, t("Geri al"), remember(placed) { editor.canUndo }) {
                finishNaming(); change(editor::undo)
            }
            ToolButton(Icons.AutoMirrored.Rounded.Redo, t("Yinele"), remember(placed) { editor.canRedo }) {
                finishNaming(); change(editor::redo)
            }
            ToolButton(Icons.Rounded.AccountTree, t("Dalları yerleştir")) { finishNaming(); change(editor::tidy) }
        }
        BoxWithConstraints(Modifier.weight(1f).clipToBounds()) {
            val size = IntSize(constraints.maxWidth, constraints.maxHeight)
            view.size = size
            LaunchedEffect(Unit) {
                view.fit(placed, size, unit)
                nav.focusNodeId?.let { id ->
                    nav.focusNodeId = null
                    session.reveal(id)
                    selected = id.takeIf { editor.node(it) != null }
                    placed.find { it.node.id == id }?.let { view.zoom = unit; view.centre(it, size) }
                }
            }
            LaunchedEffect(naming?.id, size) {
                val node = placed.find { it.node.id == naming?.id } ?: return@LaunchedEffect
                val at = view.toScreen(node.x, node.y)
                val margin = 150 * unit
                if (at.x !in margin..(size.width - margin) || at.y !in 60 * unit..(size.height - 140 * unit)) view.centre(node, size, .4f)
            }

            val taskById = remember(tasks) { tasks.associateBy { it.id } }
            val pageById = remember(pages) { pages.associateBy { it.id } }
            fun openTask(id: String?) = taskById[id]?.let { nav.editing = it }
            fun openPage(id: String?) = pageById[id]?.let { nav.openPage(it.notebookId!!, it.id) }

            var drag by remember { mutableStateOf<Drag?>(null) }
            val onTap by rememberUpdatedState { at: Offset ->
                finishNaming()
                val handle = placed.find { p ->
                    handleAt(p, p.node.parentId == null)?.let { (it - at).getDistance() < maxOf(HANDLE * 1.6f, 20 * unit / view.zoom) } == true
                }
                val hit = placed.lastOrNull { it.contains(at.x, at.y) }
                when {
                    hit != null -> {
                        val badges = badgeXs(hit)
                        when {
                            badges.first != null && at.x in badges.first!!..(badges.first!! + BADGE) && taskById[hit.node.taskId] != null ->
                                openTask(hit.node.taskId)
                            badges.second != null && at.x in badges.second!!..(badges.second!! + BADGE) && pageById[hit.node.pageId] != null ->
                                openPage(hit.node.pageId)
                            selected == hit.node.id -> name(hit.node.id, false)
                            else -> selected = hit.node.id
                        }
                    }
                    handle != null -> toggle(handle.node.id)
                    else -> selected = null
                }
            }
            val onDrop by rememberUpdatedState { d: Drag -> change { editor.moveBy(d.id, d.by.x, d.by.y) } }
            val hitTest by rememberUpdatedState { at: Offset ->
                placed.lastOrNull { it.contains(at.x, at.y, 4f) && it.node.parentId != null }?.node?.id
            }

            MapCanvas(
                placed, drag, drag?.let { d -> remember(d.id, placed) { editor.subtree(d.id) } }.orEmpty(), selected, view, glide, text,
                taskById, pageById,
                Modifier.fillMaxSize().testTag("map").semantics { contentDescription = t("Zihin haritası") }
                    .pointerInput(Unit) {
                        awaitEachGesture {
                            val down = awaitFirstDown()
                            val target = hitTest(view.toWorld(down.position))
                            var moved = false
                            var transforming = false
                            var total = Offset.Zero
                            while (true) {
                                val event = awaitPointerEvent()
                                val count = event.changes.count { it.pressed }
                                if (count == 0) break
                                if (count > 1 && !transforming) { transforming = true; drag = null }
                                val delta = event.calculatePan()
                                if (transforming) {
                                    if (count > 1) view.zoomBy(event.calculateZoom(), event.calculateCentroid(), unit)
                                    view.pan += delta
                                } else {
                                    total += delta
                                    if (!moved && total.getDistance() > viewConfiguration.touchSlop) moved = true
                                    if (moved) {
                                        if (target != null) drag = Drag(target, total / view.zoom) else view.pan += delta
                                    }
                                }
                                event.changes.forEach { if (it.positionChanged()) it.consume() }
                            }
                            val dropped = drag
                            drag = null
                            if (dropped != null) onDrop(dropped) else if (!moved && !transforming) onTap(view.toWorld(down.position))
                        }
                    },
            )

            naming?.let { current ->
                val node = placed.find { it.node.id == current.id } ?: return@let
                // The field grows away from the parent, like the branch itself.
                val side = if (node.node.parentId == null) 0f else if (node.node.x < 0) -1f else 1f
                NameField(current, view.toScreen(node.x - side * node.size.width / 2, node.y), side, { naming = current.copy(value = it) }, ::finishNaming)
            }

            Box(Modifier.align(Alignment.TopEnd).padding(8.dp)) {
                ToolButton(Icons.Rounded.CenterFocusStrong, t("Haritayı sığdır")) { view.fit(placed, size, unit) }
            }

            val node = placed.find { it.node.id == selected }?.node
            if (node == null) {
                if (placed.size == 1) Text(
                    t("Başlamak için ortadaki konuya dokunun"), Modifier.align(Alignment.BottomCenter).padding(24.dp),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            } else BranchBar(
                node, node.parentId == null, taskById[node.taskId] != null, pageById[node.pageId] != null,
                placed.first { it.node.id == node.id }.childCount > 0, Modifier.align(Alignment.BottomCenter).padding(12.dp),
                onChild = { add { editor.addChild(node.id) } },
                onSibling = { add { editor.addSibling(node.id) } },
                onRename = { name(node.id, false) },
                onPicture = { finishNaming(); picturing = node.id },
                onColor = { change { editor.setColor(node.id, it) } },
                onToggle = { toggle(node.id) },
                onTask = {
                    finishNaming()
                    if (openTask(node.taskId) == null) nav.editing = session.makeTask(node.id)
                },
                onPage = {
                    finishNaming()
                    if (openPage(node.pageId) == null) scope.launch {
                        session.makePage(node.id)?.let { nav.openPage(it.notebookId!!, it.id) }
                    }
                },
                onDelete = { finishNaming(); change { editor.delete(node.id) } },
            )
        }
    }
    picturing?.let(editor::node)?.let { node ->
        IconDialog(node, { icon -> picturing = null; change { editor.setIcon(node.id, icon) } }) { picturing = null }
    }
}

internal data class Drag(val id: String, val by: Offset)
private data class Naming(val id: String, val isNew: Boolean, val value: TextFieldValue)

/** Left edges of the task and page badges, which follow the text. */
internal fun badgeXs(p: PlacedNode): Pair<Float?, Float?> {
    val end = p.right - PAD_X
    val page = if (p.node.pageId != null) end - BADGE + 4 else null
    val task = if (p.node.taskId != null) end - BADGE * (if (page != null) 2 else 1) + 4 else null
    return task to page
}

@Composable
private fun NameField(naming: Naming, at: Offset, side: Float, onChange: (TextFieldValue) -> Unit, onDone: () -> Unit) {
    val scheme = MaterialTheme.colorScheme
    val focus = remember(naming.id) { FocusRequester() }
    Box(
        Modifier.fillMaxSize().wrapContentSize(AbsoluteAlignment.TopLeft)
            .absoluteOffset { IntOffset((at.x - 130.dp.toPx() * (1 - side)).toInt(), (at.y - 24.dp.toPx()).toInt()) }.width(260.dp)
            .background(scheme.surfaceContainerLowest, MaterialTheme.shapes.medium)
            .border(2.dp, scheme.primary, MaterialTheme.shapes.medium).padding(14.dp, 12.dp),
    ) {
        BasicTextField(
            naming.value, { onChange(it.copy(text = it.text.replace('\n', ' '))) },
            Modifier.focusRequester(focus).semantics { contentDescription = t("Dal adı") },
            textStyle = TextStyle(color = scheme.onSurface, fontSize = 16.sp), cursorBrush = SolidColor(scheme.primary), maxLines = 5,
            keyboardOptions = KeyboardOptions(KeyboardCapitalization.Sentences, imeAction = ImeAction.Done),
            keyboardActions = KeyboardActions { onDone() }, singleLine = true,
        )
        if (naming.value.text.isEmpty()) Text(t("Dal adı"), color = scheme.outline)
    }
    LaunchedEffect(naming.id) { focus.requestFocus() }
}

@Composable
private fun BarText(text: String) = Text(text, Modifier.padding(start = 6.dp))

@Composable
private fun BranchBar(
    node: MapNode, isRoot: Boolean, hasTask: Boolean, hasPage: Boolean, hasChildren: Boolean, modifier: Modifier,
    onChild: () -> Unit, onSibling: () -> Unit, onRename: () -> Unit, onPicture: () -> Unit, onColor: (Int) -> Unit, onToggle: () -> Unit,
    onTask: () -> Unit, onPage: () -> Unit, onDelete: () -> Unit,
) {
    Surface(modifier, MaterialTheme.shapes.large, MaterialTheme.colorScheme.surfaceContainerHigh, shadowElevation = 6.dp) {
        Row(Modifier.horizontalScroll(rememberScrollState()).padding(6.dp), verticalAlignment = Alignment.CenterVertically) {
            TextButton(onChild) { Icon(Icons.Rounded.SubdirectoryArrowRight, null); BarText(t("Alt dal")) }
            if (!isRoot) TextButton(onSibling) { Icon(Icons.Rounded.VerticalAlignBottom, null); BarText(t("Yan dal")) }
            TextButton(onTask) { Icon(Icons.Rounded.AddTask, null); BarText(if (hasTask) t("Göreve git") else t("Görev yap")) }
            TextButton(onPage) { Icon(Icons.AutoMirrored.Rounded.NoteAdd, null); BarText(if (hasPage) t("Nota git") else t("Not yap")) }
            VerticalDivider(Modifier.height(28.dp).padding(horizontal = 4.dp))
            ToolButton(Icons.Rounded.Edit, t("Adını değiştir"), onClick = onRename)
            ToolButton(Icons.Rounded.AutoAwesome, t("Görsel seç"), onClick = onPicture)
            if (!isRoot) {
                if (hasChildren) ToolButton(
                    if (node.collapsed) Icons.Rounded.UnfoldMore else Icons.Rounded.UnfoldLess,
                    if (node.collapsed) t("Dalı aç") else t("Dalı daralt"), onClick = onToggle,
                )
                ToolButton(Icons.Rounded.Delete, t("Dalı sil"), onClick = onDelete)
                BranchColors.forEachIndexed { i, color -> ColorDot(color, t("Renk {0}", i + 1), node.color == i) { onColor(i) } }
            }
        }
    }
}
